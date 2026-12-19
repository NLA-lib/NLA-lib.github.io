---
uid: 78b0fd5e-2147-58a6-98dd-2e3b46c51952
kind: implementation
id: small-eig
algorithm: inverse-iteration
title: Randomized shifted inverse iteration (BGS III)
summary: A Schur pair and all eigenvalues of a small matrix by Gaussian regularization, a random Hessenberg form and shifted inverse iteration, in rounded arithmetic.
status: ready
sections_collapsed: true
library_algorithm: small-eig
arithmetic_models:
- id: standard
  analyses: [inverse-iteration/bounds]
  custom_model: true
  guarantees: >-
    Scalar results satisfy $|\widehat t-t|\le u|t|$ with unit roundoff $u$. Index conversion, comparisons and natural literals through $n+1$ are exact. The disk sampler uses two independent uniform tape entries. Gaussian draws return the exact word on an independent standard-normal stream.
  arithmetic: standard
search_aliases:
- SmallEig
- Small-eigenvalue solver
- Banks Garza-Vargas Srivastava III
- BGS III
---

BGS III finds one eigenvalue at a time by randomized shifted inverse iteration. For a complex matrix $\mathbf{M}$ within the supplied norm bound, the program stores a triangular factor and an accumulator of Schur vectors. With the specified precision and sampling law, the diagonal lists all eigenvalues of a matrix within spectral-norm distance $\delta$ of $\mathbf{M}$, with probability at least $1-\varphi$. This is the backward-error guarantee of Theorem 1.1 in *Global convergence of Hessenberg shifted QR III*.

[Algorithm](#section-algorithm) · [Precision](#section-model-of-arithmetic) · [Work and storage](#section-operations-and-storage) · [Forward error](#forward) · [Contract used by BGS II](#schur-leaf)

::: implementation
schema: implementation/v1
id: counted-small-block
label: Main theorem
title: Randomized inverse iteration on a stored block
procedure:
  input:
  - name: $\mathbf{M}$
    type: Complex $N\times N$ input matrix
  - name: $n_{\max}$
    type: Order bound with $n_{\max}\ge N$
  - name: Parameters
    type: Twelve supplied parameter words
  - name: $T$
    type: Loop cap
  output:
  - name: Triangular factor
    type: Complex matrix in the original input buffer
  - name: Schur vectors
    type: Complex accumulator matrix
  algorithm: |-
    Perturb the block, reduce it to Hessenberg form, then use randomized shifts and inverse iteration to split off one eigenvalue at a time. Replay the rotations on the accumulator.

    ```text
    process active blocks with threshold Q[6]:
        keep a singleton on the diagonal
        for a larger block:
            RHess: randomize its Hessenberg form
            OneEig: find an approximate eigenvalue s
            Decouple: apply shifted QR steps with shift s
            replay the rotations on the couplings and accumulator
            zero the cut and split off the last row and column
    ```
  algorithm_sources:
  - decl:NLAlib.SmallEig.smallEigProg
work:
  operations:
  - name: Instrumented program
    count: $\le80557\,N^4(T+1)^2$
    unit: instructions
    guarantee: Each instruction, including loop control and random draws, has unit cost. The larger headline bound includes
      the program frame.
models:
  standard:
    contract:
      model_note: The Lean model adds tape reads and an exact polar-disk sampling operation to real scalar arithmetic
        with indices. Its cost charges the polar sampler as a primitive.
    work:
      cost: For admitted inputs on every tape, work and sequential span are at most $517367\,N^4(T+1)^2$ at unit instruction
        costs. This includes the program frame; the supplied parameter words are precomputed.
    space:
      storage:
      - name: Three supplied buffers
        count: $4N^2+n_p$ real words
        details: Two complex matrices and a parameter buffer of length $n_p$. Total resident memory adds the static scratch
          bound.
    evidence:
      cost_sources:
      - decl:NLAlib.SmallEig.smallEigWork
      - decl:NLAlib.SmallEig.smallEigProblem_initialBytes
    result:
      assumptions: Use standard rounding, exact bounded literals, measurable tape-local primitives, independent uniform
        and Gaussian streams, $\|\mathbf{M}\|_2\le\Sigma$, $0<\delta\le\Sigma$, $0<\varphi\le1$ and the specified roundoff
        threshold with the proved Ginibre tail records.
      accuracy: With probability at least $1-\varphi$ the diagonal lists the eigenvalues of $\mathbf{M}+\mathbf{E}$ with
        $\|\mathbf{E}\|_2\le\delta$. The [Schur theorem](#accuracy-schur) additionally bounds the accumulator’s distance
        from an exact unitary. The [forward guarantee](#forward) uses a different precision and parameter schedule.
      finite_execution:
        source: decl:NLAlib.Ops.RandomizedClaim.holds_finite
        statement: Fix the input and machine limits before sampling. The backend must pass index and word admission,
          have room for the certified resident payload and unit-cost instruction budget, and satisfy the claim's arithmetic
          and interpretation hypotheses. Its finite primitive contracts must hold on every tape of the specified law.
          With probability at least $1-\varphi$ the bounded execution meets its resource and write limits and stores
          the spectrum of a matrix within $\delta$ of $\mathbf{M}$. [Randomized claim](/explore/library/declarations/NLAlib.SmallEig.smallEigGinibreClaim/)
      sources:
      - decl:NLAlib.SmallEig.smallEigAlgorithm
      - result:small-eig-certificate-accuracy
      - decl:NLAlib.SmallEig.smallEigProg_pwrites_schur
::: end-implementation

## @procedure

For a complex matrix of order $N$, initialize the accumulator to the identity. If $N\le1$, keep the block. Otherwise add a scaled complex Gaussian perturbation using $2N^2$ real draws, then reduce the result to Hessenberg form with rounded rotations. Replay these rotations on the accumulator. With high probability the perturbation gives separated eigenvalues and bounded eigenvector conditioning.

- **Randomize.** On a block of order $d$, `RHess` rotates a fresh complex Gaussian direction to $\mathbf{e}_d$ with $d-1$ rounded Givens rotations and reduces the block to Hessenberg form again. This gives the last row sufficient eigenvector weight for the shift search. The paper uses a uniform direction on the sphere and a reflector.
- **Estimate a shift.** `OneEig` starts at a uniform sample $s$ from a disk of radius $\eta_2$. For at most $t$ rounds it tests six perturbed points at distance $\tau$ around $s$, moving to the best if its distance estimate is at most $0.66\tau$. It stops when the estimate at $s$ is at most $0.9\beta'$.
- **Estimate the distance.** `DistSpec` takes $m=2^q$ shifted QR steps at one shift, multiplies the moduli of the last diagonal entries of the triangular factors and takes $q$ square roots. This approximates $\|\mathbf{e}_n^{\mathsf T}(\mathbf{H}-s\mathbf{I})^{-m}\|^{-1/m}$ and estimates distance to the spectrum within $10\%$ under the analysis assumptions.
- **Deflate.** `Decouple` takes at most $m_2$ rounded shifted QR steps with $s$ until the last subdiagonal entry passes the threshold. The final matrix buffer holds the triangular factor and its diagonal holds the eigenvalues.

Every loop is capped, by the words $m,t,m_2\le T$ and by $2N$ rounds of the worklist, and the order-one blocks are a base case. So the run terminates on every tape (`smallEigProg_terminates`).

The twelve parameter words are computed by the library from the order bound $n_{\max}$, the norm bound $\Sigma$, the backward error $\delta$, the failure probability $\varphi$ and the two tail records (`smallEigParams`). They are supplied as exact reals, and their computation is not charged.

## @contract

{{ generated:arithmetic-model-selector }}

The machine has the standard model with unit roundoff $u$ and no overflow or underflow, index literals, exact natural literals up to $n+1$, exact natural conversion and exact comparisons. The tape has two streams: $s_U$, uniform on $[0,1]$, read by the exact polar disk sampler ($R\sqrt{t_0}\,e^{2\pi i t_1}$ from two entries), and $s_G$, standard real Gaussian, read by draws that store the tape entry. The drawn values are exact; the arithmetic after a draw is rounded. The interpretation is measurable and reads the tape only in the windows of its calls.

The probability bounds need tails for the eigenvalue gap and the eigenvector condition number of $\mathbf{M}+\gamma n^{-1/2}\mathbf{G}$. The library proves them with the records $(2048e,11/3,2/3,2)$ and $(128e,3,2,2)$ (see [pseudospectral shattering](/explore/theory/pseudospectral-shattering/)), so the theorems below are unconditional. Each also has a general form with the records as hypotheses.

**Precision.** $u\le u_{\mathrm{SmallEig}}$, the minimum of five named per-block terms at $n_{\max}$ (`uSmallEig`). For fixed tail records there are constants $e_1,e_2$ with

$$\log_2\frac1{u_{\mathrm{SmallEig}}}\le e_1\log_2^2Y+e_2,\qquad Y=\frac{4n_{\max}\Sigma}{\delta\varphi}.$$

This is `logb_inv_uSmallEig_le`: $O(\log^2)$ bits, as in Theorem 1.1. The constants are not stated in closed form.

## @resources

{{ statement:nlalib-smalleig-smalleigalgorithm-cf55d814 }}

The bound counts every instruction at unit cost: scalar operations, comparisons, index operations, draws, address computations, loop control and allocation. The constant is larger than the $80557\,(n+1)^4(T+1)^2$ of the instrumented program in `smallEig_work_le`, because the certificate also counts the frame of the program. The cap $T$ is a logarithm of $n_{\max}\Sigma/(\delta\varphi)$ up to constants. So the work is of order $n^4$ up to logarithmic factors. The paper's count is of order $n^4+n^3\log^2$.

The factor $n^4$ comes from re-randomizing the Hessenberg form after each deflation: `RHess` runs at every node of the worklist, with fresh randomness, at a cost of order $d^3$ for a block of order $d$. One random Hessenberg form followed by one-step decoupling would cost of order $n^3$, but no proof is known for it. The library keeps the per-node re-randomization, and it is open whether it is needed.

## @results

{{ statement:nlalib-smalleig-smalleigprog-pwrites-schur }}

{{ statement:nlalib-smalleig-smalleig-measurereal-not-spectrum-le-unconditional }}

The error is absolute and $\Sigma$ is an input. The paper's form is relative; it is `smallEig_relative` and its unconditional form, with $\|\mathbf{M}\|_2\le\Sigma\le c\|\mathbf{M}\|_2$ and error $\varepsilon\|\mathbf{M}\|_2$. The failure probability is split in four parts: the eigenvalue gap, the condition number, the norm of the perturbation and the worklist.

{{ statement:small-eig-forward-error }}

One list of words, chosen at $k_{\max}$, serves every order up to $k_{\max}$; in the paper the order is fixed. The proof runs the backward form at $\delta_b=\Sigma\bigl(\beta/(4(2k_{\max}+1)\Sigma)\bigr)^{k_{\max}}$ and converts the backward error to a forward one by the [Ostrowski–Elsner matching](/explore/theory/perturbation-theory/#ostrowski-elsner), which costs the exponent $k_{\max}$.

{{ statement:nlalib-smalleig-smalleigprog-randomschurleafcontract }}

This contract lets the [shifted QR program](/explore/algorithms/qr-iteration/implementations/rounded-shifted-qr/?model=bgs-iii-program) and [BGS + Dense Schur (end-to-end)](/explore/algorithms/qr-iteration/implementations/dense-schur/) use BGS III as their small-block solver.

{{ statement:small-eig-certificate-accuracy }}

## @coverage

- The formulas of the five per-block precision terms of $u_{\mathrm{SmallEig}}$, of $u^{\mathrm{fwd}}_{\mathrm{SmallEig}}$, and of the twelve parameter words.
- The guarantees of the blocks on their own: `RHess`, `OneEig`, `DistSpec`, `Decouple` and the core worklist. They are in the Library under `NLAlib.Eigensolvers.SmallEig`.
- Closed bounds for the instruction budget, the scratch and the resident memory.
- A bit-operation count. The work counts instructions of unit cost; it gives no bit costs for arithmetic or sampling.
- A rounded Gaussian or disk sampler: the drawn values are exact.

## @background

{{ generated:mathematical-method }}
