---
uid: 047838c7-4f54-5065-9952-c2fa0587c1be
kind: implementation
id: dense-schur
algorithm: qr-iteration
title: BGS + Dense Schur (end-to-end)
summary: Accepts any dense complex matrix. Regularization and Hessenberg reduction prepare the input for BGS II, which computes the triangular factor and Schur vectors.
order: 3
status: ready
sections_collapsed: true
library_algorithm: dense-schur
library_results: false
arithmetic_models:
- id: bgs-iii-program
  arithmetic: standard
  program: bgs-iii-small-block
- id: any-small-block
  arithmetic: standard
  program: any-small-block
search_aliases:
- dense Schur
- Schur decomposition
- end-to-end eigensolver
- Dense Schur solver
- Schur form of a general matrix
- Verified Schur solver
---

For any dense complex matrix $\mathbf{A}$, the program combines [BGS II shifted QR](/explore/algorithms/qr-iteration/implementations/rounded-shifted-qr/) with the [BGS III small-block solver](/explore/algorithms/inverse-iteration/implementations/small-eig/) to compute a Schur pair. Choose a relative tolerance $0<\delta\le1$ and failure probability $0<\varphi\le1$. At sufficient precision, the run terminates on every tape and the computed Schur vectors satisfy the orthogonality bound. With probability at least $1-\varphi$ the triangular factor is exactly upper triangular and the reconstruction error is at most $\delta\|\mathbf{A}\|_2$.

[Algorithm](#section-algorithm) · [Precision](#section-model-of-arithmetic) · [Work](#section-operations-and-storage) · [Accuracy](#section-accuracy) · [Verified solver](#section-the-verified-solver)

::: implementation-theorem
id: dense-schur-run
label: Main theorem
title: Dense Schur factorization
input:
- name: $\mathbf{A}$
  type: Dense complex matrix of order $N=n+1$
- name: $\delta$
  type: Tolerance, $0<\delta\le1$
- name: $\varphi$
  type: Failure budget, $0<\varphi\le1$
- name: Parameters
  type: Prescribed solver parameter words
output:
- name: $\widehat{\mathbf{T}}$
  type: Schur factor in the matrix buffer
- name: $\widehat{\mathbf{U}}$
  type: Schur-vector accumulator
- name: Status
  type: One status word
algorithm: |-
  ```text
  input: A of order N = n + 1; parameter words P, computed from (n, delta, phi)
  s := fl(||A||_F)
  if s is not positive:                      (only A = 0)
      U := I; Fl := 0; stop
  A := fl(A * fl(1 / s))
  A := A + fl(gamma / sqrt N) G              G complex Gaussian, from the Gaussian stream
  U := I
  (A, U) := Hessenberg reduction of A, with its rotations replayed on U
  (A, U, Fl) := rounded shifted QR in Schur mode on (A, U), with a small-block Schur solver
  A := fl(s A)
  output: T^ in the matrix buffer, U^, the flag Fl
  ```
assumptions: |-
  Use standard scalar rounding with exact bounded index operations, measurable tape-local primitives and independent uniform/Gaussian streams. The precision threshold and leaf depend on the selected model.
models:
  bgs-iii-program:
    assumptions: |-
      Use the BGS III small-block solver at the scheduled parameters and $u\le u_0(n,\delta,\varphi)$.
    accuracy: |-
      On every tape the solver terminates and the orthogonality defect is at most $58Ru\le\delta$, where $R$ bounds the number of rotations. With probability at least $1-\varphi$ it records flag zero, an upper triangular $\widehat{\mathbf{T}}$ and $\|\mathbf{A}-\widehat{\mathbf{U}}\widehat{\mathbf{T}}\widehat{\mathbf{U}}^{\mathsf H}\|_2\le\delta\|\mathbf{A}\|_2$.
    cost: |-
      At unit costs the static count is at most $385382\,N^3(k+1)^4(n_r+n_q+1)(F+1)(T+1)^2$. The certificate also gives the sum of its four stage bounds and glue. Parameter construction is outside the run.
    algorithm_sources:
    - decl:NLAlib.Schur.denseSchur
    storage:
    - name: Real words
      count: $4N^2+n_r+n_q+1$ supplied
      details: |-
        Two complex matrices plus parameter and flag words. The static program accounts for nested workspace.
    sources:
    - decl:NLAlib.Schur.denseSchurAlgorithm
    - decl:NLAlib.Schur.denseSchurWork
    - decl:NLAlib.Schur.denseSchur_work_le
    - result:dense-schur-certificate-accuracy
    - decl:NLAlib.Schur.denseSchur_terminates
    operations:
    - name: Normalize and regularize
      count: $120N^2+201N^2$
      guarantee: One call to each stage.
    - name: Reduce to Hessenberg form
      count: $2998N^3$
      guarantee: Reduce the matrix and track the accumulator.
    - name: Solve the Hessenberg problem
      count: $381583N^3(k+1)^4(n_r+n_q+1)(F+1)(T+1)^2$
      guarantee: Includes the BGS III leaf at its scheduled sizes.
    - name: Compose the stages
      count: $128(N+1)^2$
      guarantee: Additional unit-cost bound for the pipeline.
    finite_execution:
      source: decl:NLAlib.Ops.RandomizedClaim.holds_finite
      statement: |-
        Fix the input and machine limits before sampling. The backend must pass index and word admission, have room for the certified resident payload and unit-cost instruction budget, and satisfy the claim's arithmetic and interpretation hypotheses. Its finite primitive contracts must hold on every tape of the specified law. With probability at least $1-\varphi$ the bounded run meets its resource and write limits, records a zero flag, and returns the stated Schur factors. [Randomized claim](/explore/library/declarations/NLAlib.Schur.denseSchurClaim/)
  any-small-block:
    assumptions: |-
      Supply a leaf meeting the [Schur contract at the required tolerance](?model=any-small-block#section-model-of-arithmetic), including its failure and rotation bounds; require $u\le u_{\rm DenseSchurWith}$.
    accuracy: |-
      With probability at least $1-\varphi$ the run records flag zero, an upper triangular factor, reconstruction error at most $\delta\|\mathbf{A}\|_2$ and orthogonality defect at most $58Ru$, with $R$ evaluated for this leaf.
    cost: |-
      A pipeline certificate needs costs and contracts for the supplied components. Its work combines the stage terms and glue. The fixed BGS III work and bit counts do not price an arbitrary leaf.
    algorithm_sources:
    - decl:NLAlib.Schur.denseSchurWith
    sources:
    - result:dense-schur-small-block-oracle
    - decl:NLAlib.Schur.schurPipelineAlgorithm
    operations:
    - name: Pipeline stages
      count: Four stage bounds
      guarantee: |-
        Add the supplied normalization, regularization, Hessenberg reduction and shifted QR bounds to the pipeline overhead.
    storage:
    - name: Four supplied buffers
      count: $4N^2+n_r+n_q+1$ real words
      details: |-
        Matrix, parameters, accumulator and flag. Scratch depends on the chosen stage implementations.
::: end-implementation-theorem

## Algorithm

The program scales the matrix, regularizes it by a small Gaussian perturbation, reduces it to Hessenberg form, runs shifted QR with accumulation, and scales back.

The parameter words depend only on $(n,\delta,\varphi)$. They are supplied as exact reals, and their computation is not charged. Complex entries are stored as adjacent real and imaginary words. The supplied buffers are the matrix ($2(n+1)^2$ words, overwritten by $\widehat{\mathbf{T}}$), the parameter words, the accumulator ($2(n+1)^2$ words, written with $\widehat{\mathbf{U}}$) and the one-word flag.

The internal parameters are $\delta'=\delta/(16\sqrt{n+1})$ for the regularizer and the core, a class $(B,\Gamma)$ reached by the regularizer, the class $(2B,\Gamma/2)$ and norm bound $8$ for the core, its shift degree $k$, iteration cap $F$ and small-block loop cap $T$. The rotation count is

$$R=(n+1)^2+2(n+1)\bigl(F(k+1+n_p)\,k(n+1)+2k(k+2)\bigr)+(n+1)R_L,$$

with $n_p$ the core's words after its threshold and $R_L$ the count of one call of the small-block solver.

### Stages

Each stage is a routine parameter of the pipeline `schurPipelineWith` with its own contract. A different routine that meets a contract can replace the stage.

- **Norm estimate.** `frobNormStage` meets `FrobNormEstimateContract`. $\tfrac12\|\mathbf{A}\|_{\mathsf{F}}\le s\le2\|\mathbf{A}\|_{\mathsf{F}}$.
- **Regularizer.** `ginibrePerturb` meets `RandomRegularizerContract`. Error $\delta'/2$, failure $3\varphi/8$, output in the class $(B,\Gamma)$.
- **Hessenberg reducer.** `hessenbergReduceQ` meets `HessenbergReducerContract`. Accumulator error $27(n+1)^2u$, backward error $50(n+1)^2u$ relative to the norm.
- **Schur core.** `roundedShQRSchurWith L` ([BGS II](/explore/algorithms/qr-iteration/implementations/rounded-shifted-qr/)) meets `RandomSchurCoreContract`. Backward error $\delta'$, failure $\varphi/2$, accumulator error $(1+24u)^{R_c}-1$.
- **Small-block solver `L`.** `smallEigProg` ([BGS III](/explore/algorithms/inverse-iteration/implementations/small-eig/)) meets `RandomSchurLeafContract`. Schur pair of a block of order at most $k$ and norm at most $32$.

{{ statement:nlalib-schur-schurpipelinewith-measurereal-not-schur-le }}

The certificate from component data, `schurPipelineAlgorithm`, has work and span equal to the sum of the stages' work bounds and a glue term $128(n+2)^2$, so a swapped stage swaps its cost term.

## Model of arithmetic

{{ generated:arithmetic-model-selector }}

Both models have the same machine: the standard model with unit roundoff $u$ and no overflow or underflow, exact natural literals up to $n+1$, exact index operations and comparisons, and draws that store the tape entry. The tape has a stream $s_U$ uniform on $[0,1]$, read by an exact polar disk sampler, and a stream $s_G$ with the standard real Gaussian law. The interpretation is measurable and reads the tape only in the windows of its calls.

::: model bgs-iii-program
**The small-block solver is the [BGS III program](/explore/algorithms/inverse-iteration/implementations/small-eig/).** The operation model has no eigenvalue kernel. The random-matrix tails the analysis needs are proved in the library ([pseudospectral shattering](/explore/theory/pseudospectral-shattering/)), so no hypothesis on them appears.

**Precision.** $u\le u_0$ = `uDenseSchur`$(n,\delta,\varphi)$, an explicit minimum of nine terms. There are absolute constants $c_1,c_2$ with

$$\log_2\frac1{u_0}\le c_1L^4(\log_2L+1)^2+c_2,\qquad L=\log_2\frac{4(n+1)}{\delta\varphi}.$$

The constants are not stated in closed form (`logb_inv_uDenseSchur_le`).
::: end-model

::: model any-small-block
**The small-block solver is a routine parameter `L`.** The program is `denseSchurWith sG L`. Its contract (`RandomSchurLeafContract`) is a hypothesis: on blocks of order at most $\min(k,n+1)$ and norm at most $32$, with twelve parameter words and the cap $T$, except with probability $\varphi_L$ it stores an upper triangular $\mathbf{T}_b$ and an accumulator $\mathbf{U}_b$ with $\mathbf{T}_b=\mathbf{V}_b^{\mathsf{H}}(\mathbf{B}+\mathbf{F})\mathbf{V}_b$, $\|\mathbf{F}\|_2\le\beta_L$ and $\|\mathbf{U}_b-\mathbf{V}_b\|_2\le\varepsilon_L$ for an exact unitary $\mathbf{V}_b$. The theorem assumes $0\le\beta_L\le$ `denseSchurLeafAccuracy`, $0\le\varphi_L\le$ `denseSchurLeafFailure` and $0\le\varepsilon_L\le(1+24u)^{R_L}-1$.

**Precision.** $u\le$ `uDenseSchurWith`$(n,\delta,\varphi,n_p,R_L)$, an explicit minimum of eight terms. The polylogarithmic bit bound is specific to the BGS III solver.
::: end-model

## Operations and Storage

Work counts instructions: every scalar operation, comparison, index operation, draw, address computation, loop control and allocation costs one unit of work and span. The bounds hold on every tape. Budget, scratch and resident memory are bounded by the static count of the program; this page gives no closed formula for them.

::: model bgs-iii-program
{{ statement:nlalib-schur-denseschuralgorithm-90192996 }}

The instrumented static count of the program is at most $385382(n+1)^3(k+1)^4(n_r+n_q+1)(F+1)(T+1)^2$ (`denseSchur_work_le`). At the parameters of the solver it is at most $C(n+1)^3L^9(\log_2L+1)^6$ (`denseSchur_work_le_polylog`), with $L$ as above and an absolute constant $C$ that is not stated in closed form.
::: end-model

::: model any-small-block
The library states no closed work bound for a general `L`. The certificate from component data adds the work bound supplied for each stage, as described under [the stages](#swappable-stages).
::: end-model

## Accuracy

::: model bgs-iii-program
{{ statement:dense-schur-backward-error }}

{{ statement:nlalib-schur-denseschur-terminates }}

{{ statement:dense-schur-eigenvalues }}

{{ statement:dense-schur-exact-unitary }}

{{ statement:dense-schur-certificate-accuracy }}
::: end-model

::: model any-small-block
{{ statement:dense-schur-small-block-oracle }}
::: end-model

## The verified solver

::: implementation-theorem
id: verified-schur-run
label: Verified solver
title: One-shot verified Schur factorization
input: |-
  Any dense complex matrix $A$ of order $N=n+1$, tolerance $0<\delta\le1$, failure budget $0<\varphi\le1$ and the specified parameter words.
output: |-
  The matrix holds $\widehat T$, the accumulator holds $\widehat U$, and one word holds the status.
algorithm: |-
  Keep a copy of $A$, run the dense solver once, zero the strict lower triangle and check the residual with a guard for rounding error.
models:
  bgs-iii-program:
    assumptions: |-
      Use the concrete dense Schur solver at $\delta_{\rm int}=\delta/(16N)$, its uniform and Gaussian streams, and $u\le u_{\rm ver}$ including the guard threshold.
    accuracy: |-
      On every tape a zero flag certifies an upper triangular factor and residual at most $\delta\|A\|_2$. The orthogonality bound holds on every tape and $\Pr[\mathrm{flag}\ne0]\le\varphi$.
    cost: |-
      Work and span are bounded by the dense solver monomial plus $1619N^3+32N^2+128$ instructions for the check, copy and frames.
    algorithm_sources:
    - decl:NLAlib.Schur.verifiedSchur
    sources:
    - result:verified-schur-every-tape
    - result:verified-schur-failure
    - decl:NLAlib.Schur.verifiedSchurAlgorithm
    - decl:NLAlib.Schur.verifiedSchurWork
    finite_execution:
      source: decl:NLAlib.Ops.RandomizedClaim.holds_finite
      statement: |-
        Fix the input and machine limits before sampling. The backend must pass index and word admission, have room for the certified resident payload and unit-cost instruction budget, and satisfy the claim's arithmetic and interpretation hypotheses. Its finite primitive contracts must hold on every tape of the specified law. With probability at least $1-\varphi$ the bounded run meets its resource and write limits and returns an accepted Schur pair with the stated reconstruction and orthogonality bounds. [Randomized claim](/explore/library/declarations/NLAlib.Schur.verifiedSchurClaim/)
  any-small-block:
    assumptions: |-
      Require a terminating underlying solver satisfying the generic write, accumulator, and probabilistic accuracy hypotheses of the checker. A supplied leaf alone does not establish those hypotheses for the full solver.
    accuracy: |-
      The residual check gives flag-conditional accuracy; a probabilistically accurate underlying solver passes subject to the checker’s bounds.
    cost: |-
      Charge the supplied solver, copy and residual check. The library’s concrete verified certificate instantiates BGS III.
    sources:
    - decl:NLAlib.Schur.verifiedSchurWith_writes
    - decl:NLAlib.Schur.verifiedSchurWith_measureReal_not_flag_le
    algorithm_sources:
    - decl:NLAlib.Schur.verifiedSchurWith
operations:
- name: Candidate solve
  count: 1 solver call
  guarantee: The checker retains the original input throughout the underlying solve.
- name: Residual check
  count: 1 per returned candidate
  guarantee: |-
    Zero the strict lower triangle and evaluate the guarded residual; the routine performs no retry.
storage:
- name: Original matrix copy
  count: $2N^2$ additional real words
  details: |-
    The copy remains live across the solve and residual check. Total memory also includes the supplied buffers and nested workspace.
::: end-implementation-theorem

The theorems above are Monte Carlo: on a bad tape the run may store the flag $0$ with an inaccurate pair. A Schur form can be checked afterwards, so the library also proves a verified solver, `verifiedSchurWith Solve`. It copies $\mathbf{A}$, runs the Schur solver `Solve`, and then runs the residual check `schurResidualCheck` on the copy and the output. **On every tape, the flag $0$ implies the accuracy guarantee. Only the chance of a nonzero flag is probabilistic.** The solver runs once: the library proves no retry loop.

The check takes a tolerance $\theta$ and a guard word $\kappa$. It overwrites the strict lower triangle of $\widehat{\mathbf{T}}$ with exact zeros, computes $\mathbf{D}=\mathrm{fl}(\mathbf{A}-\mathrm{fl}(\mathrm{fl}(\widehat{\mathbf{U}}\widehat{\mathbf{T}})\widehat{\mathbf{U}}^{\mathsf{H}}))$, and estimates the Frobenius norms $\hat r,\hat a,\hat w,\hat t$ of $\mathbf{D},\mathbf{A},\widehat{\mathbf{U}},\widehat{\mathbf{T}}$. With the guard $\hat g=\mathrm{fl}(\mathrm{fl}(\mathrm{fl}(\hat w\hat w)\hat t)\kappa)$, it stores the flag $0$ if $\mathrm{fl}(\hat r+\hat g)\le\mathrm{fl}(\hat a\theta)$ and $1$ otherwise. The guard covers the rounding of the check itself. The check costs at most $1619(n+1)^3$ instructions.

{{ statement:nlalib-schur-verifiedschurwith-writes }}

{{ statement:nlalib-schur-verifiedschurwith-measurereal-not-flag-le }}

::: model bgs-iii-program
**The instance.** The program `verifiedSchur` is `verifiedSchurWith (denseSchur sG)`. It runs the dense solver at the internal accuracy $\delta_{\mathrm{int}}=\delta/(16(n+1))$, with $\theta=\delta/(2\sqrt{n+1})$ and $\kappa=32(n+2)^2u$, so one parameter word depends on the machine's unit roundoff. The precision threshold is

$$u\le u_{\mathrm{ver}}=\min\Bigl(u_0(n,\delta_{\mathrm{int}},\varphi),\ \frac{\theta}{4096(n+2)^3}\Bigr)\qquad(\texttt{uVerifiedSchur}).$$

{{ statement:verified-schur-every-tape }}

{{ statement:verified-schur-failure }}

{{ statement:nlalib-schur-verifiedschuralgorithm-cbea4e58 }}

{{ statement:verified-schur-certificate }}
::: end-model

::: model any-small-block
The library instantiates the verified solver at the BGS III program. For another small-block solver, the two general theorems above apply once `denseSchurWith sG L` is shown to meet their hypotheses; the library does not state that instance.
::: end-model

## Not yet presented

- A bit bound for the verified threshold $u_{\mathrm{ver}}$; the bit bound above is for $u_0$.
- The formulas of the terms of the precision threshold $u_0$ that come from the regularizer, the core and the small-block solver, and of the parameter words.
- Closed bounds for the instruction budget, the scratch and the resident memory.
- A bit-operation count. The work counts instructions of unit cost; it gives no bit costs for arithmetic or sampling.
- A rounded Gaussian or disk sampler: the drawn values are exact.

## Mathematical method

{{ generated:mathematical-method }}
