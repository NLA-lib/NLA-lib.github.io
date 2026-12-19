---
uid: 0a0a5104-3c54-5190-8069-fd563331d2d5
kind: implementation
id: rounded-shifted-qr
algorithm: qr-iteration
title: Finite-precision Hessenberg shifted QR (BGS II)
order: 2
summary: Computes a Schur pair for a Hessenberg matrix with separated eigenvalues and bounded eigenvector conditioning. The randomized small-block solver can be supplied by BGS III.
status: ready
sections_collapsed: true
library_algorithm: shifted-qr-rounded
library_results: false
arithmetic_models:
- id: any-small-block
  analyses: [qr-iteration/bounds]
  custom_model: true
  guarantees: >-
    Scalar instructions obey standard relative rounding with unit roundoff $u$. The admitted bounded indices and comparisons are exact. The supplied small-block solver must meet the backward-error, accumulator and failure-probability bounds of its leaf contract. [Model and bounds](#section-model-of-arithmetic)
  arithmetic: standard
  program: any-small-block
  aliases: [standard, small-eig-oracle]
- id: bgs-iii-program
  analyses: [qr-iteration/bounds]
  custom_model: true
  guarantees: >-
    Scalar instructions obey standard relative rounding with unit roundoff $u$. The admitted bounded indices and comparisons are exact. The BGS III small-block program reads its prescribed independent random streams. [Model and bounds](#section-model-of-arithmetic)
  arithmetic: standard
  program: bgs-iii-small-block
  aliases: [small-eig-program]
search_aliases:
- Finite precision (BGS II)
- Rounded shifted QR solver
- Finite-precision shifted QR
- Shifted QR without an oracle
- Rounded Hessenberg Schur form
---

For an upper Hessenberg matrix with separated eigenvalues and bounded eigenvector conditioning, this implementation of BGS II computes a Schur pair in rounded arithmetic. Under the stated assumptions, with probability at least $1-\varphi$ it stores an exactly upper triangular factor whose diagonal gives the eigenvalues of a nearby matrix. The accumulated rotations supply the Schur vectors. The analysis follows Theorem 6.3 of *Global convergence of Hessenberg shifted QR II*.

Supply a routine satisfying the small-block Schur contract, or use the [BGS III solver](/explore/algorithms/inverse-iteration/implementations/small-eig/). For a general dense input, start with [dense Schur](/explore/algorithms/qr-iteration/implementations/dense-schur/).

[Algorithm](#section-algorithm) · [Schur error bounds](#section-shape-of-the-guarantee) · [Precision](#section-model-of-arithmetic) · [Cost](#section-operations-and-storage)

::: implementation
schema: implementation/v1
id: rounded-deflation
label: Main theorem
title: Finite-precision Hessenberg shifted QR
procedure:
  input:
  - name: $\mathbf{H}$
    type: Complex upper Hessenberg matrix of order $N=n+1$
  - name: $B,\Gamma,\Sigma$
    type: Conditioning, separation and norm bounds used to prepare the parameter words.
  - name: $\delta,\varphi$
    type: Backward-error tolerance and failure budget used to prepare the parameter words.
  - name: Parameters
    type: Stored threshold and $n_p$ precomputed words. The dimensions supply shift degree $k$, outer iteration cap $F$
      and small-block cap $T$.
  - name: $\mathbf{U}_0$
    type: Initial accumulator
  output:
  - name: Matrix
    type: Updated matrix buffer, exactly upper triangular on success
  - name: Accumulator
    type: Updated Schur-vector matrix
  - name: Status
    type: Failure flag
  algorithm: |-
    Scan the deflation worklist, solve terminal blocks, and apply regularized Ritz and exceptional shifts to larger blocks. Replay committed rotations on the couplings and accumulator.

    ```text
    set the failure word to 0 and enqueue the full matrix
    for at most 2N rounds, while a block remains:
        copy the next block to the work matrix
        if its order is at most k:
            solve it with the small-block Schur solver
            store its triangular factor
            apply its Schur vectors to the couplings and accumulator
        otherwise:
            run at most F decoupling rounds and log committed rotations
            scan the bottom k subdiagonal entries against threshold t
            if decoupling failed or no entry passes: flag failure and stop
            replay the rotations on the couplings and accumulator
            zero the passing entry, write back and enqueue both children
    if blocks remain: flag failure
    ```
result:
  assumptions: Supply the exact index and literal contracts, standard scalar rounding, the prescribed disk samples, admissible
    sizes, $0<\delta\le\Sigma$ and $0<\varphi\le1$. Precompute the parameter words.
models:
  any-small-block:
    contract:
      model_note: The supplied small-block solver must satisfy the leaf contract and is counted through its body. Scalar,
        index, sampling, comparison and bookkeeping instructions each cost one op.
    procedure:
      algorithm_sources:
      - decl:NLAlib.ShiftedQR.roundedShQRSchurWith
    work:
      cost: $J$ is the static instruction count after substituting the supplied small-block solver. The selected routine
        determines this count. The general execution theorem bounds work and scratch on successful runs. The supplied
        solver determines the cost of its calls.
      operation_measure: work
      operations:
      - name: Total work
        total: true
        count: $\le J$
        unit: ops
        guarantee: Whole-program work on each execution.
        operations:
        - &id001
          name: Scalar arithmetic and words
          charge: instructions
          count: $\le J$
          unit: ops
          guarantee: These instructions share the whole-program count $J$.
          operations:
          - name: Addition
            primitive: addition
            count: $\le J$
            unit: calls
            guarantee: For $t=x+y$, the returned word $z$ satisfies $|z-t|\le u|t|$.
            contract: true
            work_per_call: 1 op
          - name: Subtraction
            primitive: subtraction
            count: $\le J$
            unit: calls
            guarantee: For $t=x-y$, the returned word $z$ satisfies $|z-t|\le u|t|$.
            contract: true
            work_per_call: 1 op
          - name: Multiplication
            primitive: multiplication
            count: $\le J$
            unit: calls
            guarantee: For $t=xy$, the returned word $z$ satisfies $|z-t|\le u|t|$.
            contract: true
            work_per_call: 1 op
          - name: Division
            primitive: division
            count: $\le J$
            unit: calls
            guarantee: For $t=x/y$ with a nonzero divisor, the returned word $z$ satisfies $|z-t|\le u|t|$.
            contract: true
            work_per_call: 1 op
          - name: Square root
            primitive: square-root
            count: $\le J$
            unit: calls
            guarantee: For $t=\sqrt{x}$ with $x\ge0$, the returned word $z$ satisfies $|z-t|\le u|t|$.
            contract: true
            work_per_call: 1 op
          - name: Negation
            primitive: negation
            count: $\le J$
            unit: calls
            guarantee: Return $-x$ exactly.
            contract: true
            work_per_call: 1 op
          - name: Scalar copy
            primitive: scalar-copy
            count: $\le J$
            unit: calls
            guarantee: Preserve the stored word.
            contract: true
            work_per_call: 1 op
          - name: Scalar literal
            primitive: scalar-literal
            count: $\le J$
            unit: calls
            guarantee: For a rational literal $t$, the returned word $z$ satisfies $|z-t|\le u|t|$.
            contract: true
            work_per_call: 1 op
        - name: Indices and comparisons
          charge: instructions
          count: $\le J$
          unit: ops
          guarantee: These instructions share the whole-program count $J$.
          operations:
          - &id002
            name: Index literal
            primitive: index-literal
            count: $\le J$
            unit: calls
            guarantee: Write the admitted dimension as a word.
            contract: true
            work_per_call: 1 op
          - &id003
            name: Index copy
            primitive: index-copy
            count: $\le J$
            unit: calls
            guarantee: Copy the stored index.
            contract: true
            work_per_call: 1 op
          - &id004
            name: Index to scalar
            primitive: index-to-scalar
            count: $\le J$
            unit: calls
            guarantee: Convert a bounded dimension to a scalar word.
            contract: true
            work_per_call: 1 op
          - &id005
            name: Less than
            primitive: less-than
            count: $\le J$
            unit: calls
            guarantee: Compare two decoded words using $<$.
            contract: true
            work_per_call: 1 op
          - &id006
            name: Less than or equal
            primitive: less-than-or-equal
            count: $\le J$
            unit: calls
            guarantee: Compare two decoded words using $\le$.
            contract: true
            work_per_call: 1 op
          - name: Equality
            primitive: equality
            count: $\le J$
            unit: calls
            guarantee: Test equality of the decoded words.
            contract: true
            work_per_call: 1 op
          - &id007
            name: Zero test
            primitive: zero-test
            count: $\le J$
            unit: calls
            guarantee: Test equality to zero.
            contract: true
            work_per_call: 1 op
          - &id008
            name: Positive test
            primitive: positive-test
            count: $\le J$
            unit: calls
            guarantee: Test positivity.
            contract: true
            work_per_call: 1 op
          - &id009
            name: Read unsigned index
            primitive: read-unsigned-index
            count: $\le J$
            unit: calls
            guarantee: Read a representable nonnegative integer.
            contract: true
            work_per_call: 1 op
          - name: Floor scalar to index
            primitive: floor-scalar-to-index
            count: $\le J$
            unit: calls
            guarantee: Read the floor of a nonnegative scalar within the admitted range.
            contract: true
            work_per_call: 1 op
        - &id010
          name: Sampling
          charge: instructions
          count: $\le J$
          unit: ops
          guarantee: These instructions share the whole-program count $J$.
          operations:
          - name: Scalar draw
            primitive: tape-draw
            count: $\le J$
            unit: calls
            guarantee: Read the next variate on the designated stream with the prescribed law.
            contract: true
            work_per_call: 1 op
          - name: Polar disk sample
            primitive: polar-disk-sample
            count: $\le J$
            unit: calls
            guarantee: Return the disk perturbation specified by the sampler on the uniform stream.
            contract: true
            work_per_call: 1 op
        - &id011
          name: Bookkeeping
          charge: instructions
          count: $\le J$
          unit: ops
          guarantee: These instructions share the whole-program count $J$.
          operations:
          - name: Read index variable
            primitive: read-index-variable
            count: $\le J$
            unit: calls
            guarantee: Read an index variable.
            contract: true
            work_per_call: 1 op
          - name: Read index constant
            primitive: read-index-constant
            count: $\le J$
            unit: calls
            guarantee: Read a natural literal.
            contract: true
            work_per_call: 1 op
          - name: Index addition
            primitive: index-addition
            count: $\le J$
            unit: calls
            guarantee: Add the index operands.
            contract: true
            work_per_call: 1 op
          - name: Index subtraction
            primitive: index-subtraction
            count: $\le J$
            unit: calls
            guarantee: Compute truncated natural subtraction.
            contract: true
            work_per_call: 1 op
          - name: Index multiplication
            primitive: index-multiplication
            count: $\le J$
            unit: calls
            guarantee: Multiply the index operands.
            contract: true
            work_per_call: 1 op
          - name: Index division
            primitive: index-division
            count: $\le J$
            unit: calls
            guarantee: Compute natural quotient.
            contract: true
            work_per_call: 1 op
          - name: Resolve operand address
            primitive: resolve-operand-address
            count: $\le J$
            unit: calls
            guarantee: Resolve the buffer and offset of an operand.
            contract: true
            work_per_call: 1 op
          - name: Skip
            primitive: skip
            count: $\le J$
            unit: calls
            guarantee: Execute an empty statement.
            contract: true
            work_per_call: 1 op
          - name: Sequence
            primitive: sequence
            count: $\le J$
            unit: calls
            guarantee: Execute statements in sequence.
            contract: true
            work_per_call: 1 op
          - name: Choose branch
            primitive: choose-branch
            count: $\le J$
            unit: calls
            guarantee: Select the prescribed branch.
            contract: true
            work_per_call: 1 op
          - name: Loop control
            primitive: loop-control
            count: $\le J$
            unit: calls
            guarantee: Evaluate loop control.
            contract: true
            work_per_call: 1 op
          - name: Loop iteration
            primitive: loop-iteration
            count: $\le J$
            unit: calls
            guarantee: Advance a loop iteration.
            contract: true
            work_per_call: 1 op
          - name: Early loop exit
            primitive: early-loop-exit
            count: $\le J$
            unit: calls
            guarantee: Leave the capped loop.
            contract: true
            work_per_call: 1 op
          - name: Bind index
            primitive: bind-index
            count: $\le J$
            unit: calls
            guarantee: Bind the result of an index query.
            contract: true
            work_per_call: 1 op
          - name: Allocate buffer
            primitive: allocate-buffer
            count: $\le J$
            unit: calls
            guarantee: Allocate a scoped buffer.
            contract: true
            work_per_call: 1 op
          - name: Release buffer
            primitive: release-buffer
            count: $\le J$
            unit: calls
            guarantee: Release the scoped buffer.
            contract: true
            work_per_call: 1 op
          - name: Enter procedure frame
            primitive: enter-procedure-frame
            count: $\le J$
            unit: calls
            guarantee: Enter the callee environment.
            contract: true
            work_per_call: 1 op
      work_breakdown_note: Let $J$ be the unit-weight static instruction budget of the selected program after substituting
        the supplied leaf. The leaf contributes the operations of its body, including any calls on smaller blocks. Each
        listed primitive count is bounded by the same joint instruction budget.
    space:
      peak_memory: $\le 4N^2+n_p+2+S_L$ real-word cells
      storage:
      - name: Supplied storage
        count: $4N^2+n_p+2$ cells
        details: Hessenberg matrix, accumulator, parameter array, threshold and flag.
      - name: Peak scratch
        count: $\le S_L$ cells
        details: Here $S_L$ is the static peak of the selected program with the supplied implementation linked, including
          simultaneously live caller and callee scratch.
      memory_notes: $S_L$ is the peak scratch of the complete program with the supplied small-block solver.
    evidence:
      cost_sources:
      - decl:NLAlib.Ops.staticCost
      - decl:NLAlib.Ops.staticPeak
      - decl:NLAlib.Ops.exec_static
    result:
      assumptions: The supplied leaf meets the [small-block contract](?model=any-small-block#section-model-of-arithmetic),
        including backward, accumulator and failure tolerances. Require the QR and replay roundoff thresholds.
      accuracy: With probability at least $1-\varphi$ the flag is zero and $\widehat{\mathbf{T}}=\mathbf{W}^{\mathsf
        H}(\mathbf{H}+\mathbf{E})\mathbf{W}$ for unitary $\mathbf{W}$ and $\|\mathbf{E}\|_2\le\delta$. The [rotation
        bound](#section-shape-of-the-guarantee) controls $\|\widehat{\mathbf{U}}-\mathbf{U}_0 \mathbf{W}\|_2$.
      sources:
      - result:shifted-qr-rounded-schur-any-leaf
      - decl:NLAlib.ShiftedQR.roundedShQRWith_measureReal_not_spectrum_le
  bgs-iii-program:
    contract:
      model_note: This program uses the SmallEig scalar/index model with tape reads and a unit-price polar-disk sampler.
    procedure:
      algorithm_sources:
      - decl:NLAlib.ShiftedQR.shqrSmallEigRoutine
      - decl:NLAlib.ShiftedQR.roundedShQRSchur
    work:
      cost: The work bound includes the linked SmallEig routine. Each primitive and each structural instruction costs
        one unit. The rows below share the total budget $J$.
      operation_measure: work
      operations:
      - name: Total work
        total: true
        count: $O(N^3(k+1)^4(n_p+1)(F+1)(T+1)^2)$
        unit: ops
        guarantee: Whole-program work on each execution.
        operations:
        - *id001
        - name: Indices and comparisons
          charge: instructions
          count: $\le J$
          unit: ops
          guarantee: These instructions share the whole-program count $J$.
          operations:
          - *id002
          - *id003
          - *id004
          - *id005
          - *id006
          - name: Equality
            primitive: equality
            count: $0$
            unit: calls
            guarantee: Test equality of the decoded words.
            contract: true
            work_per_call: 1 op
            unused: true
          - *id007
          - *id008
          - *id009
          - name: Floor scalar to index
            primitive: floor-scalar-to-index
            count: $0$
            unit: calls
            guarantee: Read the floor of a nonnegative scalar within the admitted range.
            contract: true
            work_per_call: 1 op
            unused: true
        - *id010
        - *id011
      work_breakdown_note: Put $J=969381N^3(k+1)^4(n_p+1)(F+1)(T+1)^2$. Shift trials, committed rotations, replay, worklist
        operations and the BGS III leaf all execute inside the counted program. Each listed primitive count is bounded
        by the same joint instruction budget.
    space:
      peak_memory:
        if_declaration: NLAlib.ShiftedQR.shqrSmallEig_scratch_le
        present: $\le 4N^2+n_p+2+179N^2(k+1)^2(n_p+1)(F+1)(T+1)$ real-word cells
        absent: Caller storage plus the static scratch bound of the executed program.
      storage:
      - name: Supplied storage
        count: $4N^2+n_p+2$ cells
        details: Hessenberg matrix, accumulator, parameter array, threshold and flag.
      - if_declaration: NLAlib.ShiftedQR.shqrSmallEig_scratch_le
        present:
          name: Peak scratch
          count: $\le 179N^2(k+1)^2(n_p+1)(F+1)(T+1)$ cells
          details: The bound uses the maximum across successive stages, branches and iterations and adds the sizes of
            nested live allocations.
    evidence:
      cost_sources:
      - decl:NLAlib.ShiftedQR.shqrSmallEigWork
      - if_declaration: NLAlib.ShiftedQR.shqrSmallEig_scratch_le
        present: decl:NLAlib.ShiftedQR.shqrSmallEig_scratch_le
    result:
      assumptions: Use the fixed BGS III program, its independent Gaussian and uniform streams, and the full $u_{\rm
        ShQRSchur}$ threshold including replay. The counted certificate initializes the accumulator at the identity.
      accuracy: The Schur theorem gives the backward and accumulator bounds. On the counted run, the diagonal lists the
        spectrum of some $\mathbf{H}+\mathbf{E}$ with $\|\mathbf{E}\|_2\le\delta$ with probability at least $1-\varphi$.
      finite_execution:
        source: decl:NLAlib.Ops.RandomizedClaim.holds_finite
        statement: Fix the input and machine limits before sampling. The backend must pass index and word admission,
          have room for the certified resident payload and unit-cost instruction budget, and satisfy the claim's arithmetic
          and interpretation hypotheses. Its finite primitive contracts must hold on every tape of the specified law.
          With the counted BGS III leaf, the bounded run meets its resource and write limits and returns the spectrum
          of a matrix within $\delta$ of $\mathbf{H}$ with probability at least $1-\varphi$. [Randomized claim](/explore/library/declarations/NLAlib.ShiftedQR.shqrSmallEigGinibreClaim/)
      sources:
      - decl:NLAlib.ShiftedQR.roundedShQRSchur_measureReal_not_schur_le
      - result:shifted-qr-rounded-small-eig-certificate-accuracy
::: end-implementation

## @procedure

The worklist holds active diagonal blocks. Let $N=n+1$ be the matrix order and $k$ the shift degree. Each split writes an exact zero on the subdiagonal. The backward-error bound accounts for the discarded entries.

A decoupling round alternates two steps until a bottom subdiagonal entry $h$ satisfies $|h|^2\le t_L$.

1. **Regularize the Ritz values.** Read the eigenvalue estimates from the small-block solver’s triangular factor for the trailing $k\times k$ block. Perturb each estimate by an independent uniform disk sample. Return the shifts if they pass the optimality test. Otherwise try each as a degree-$k$ shift in turn.
2. **Choose a shift.** In $\mathrm{Sh}_{k,B}$, `Find` selects a promising shift $r$ by binary search. Accept its rounded degree-$k$ step if it contracts the potential $\psi_k$ by the factor $1-\gamma$. Otherwise `Exc` tries exceptional shifts around $r$ on a randomly translated disk net.

### Inputs and buffers

Complex entries are stored as adjacent real and imaginary words. The program is supplied five buffers:

| Buffer | On input | On output |
| --- | --- | --- |
| Matrix, $2(n+1)^2$ words | $\mathbf{H}$ | $\widehat{\mathbf{T}}$ (the input is overwritten) |
| Threshold, $1$ word | Deflation threshold $t$ | Unchanged |
| Parameters, $n_p$ words | Parameter words | Unchanged |
| Accumulator, $2(n+1)^2$ words | A stored matrix $\mathbf{U}_0$ | $\widehat{\mathbf{U}}$ |
| Failure, $1$ word | Any | $0$ on success |

Its sizes are the order $n+1$, the shift degree $k$, the number $n_p$ of parameter words, the iteration cap $F$ and the cap $T$ of the small-block solver's loops. The certificate below starts from $\mathbf{U}_0=\mathbf{I}$.

### Parameters

The caller chooses five reals: a condition bound $B\ge1$, a separation $\Gamma>0$, a norm bound $\Sigma$, a backward error $0<\delta\le\Sigma$ and a failure probability $0<\varphi\le1$. The library computes the rest from them; the parameter words are supplied as exact reals and their computation is not charged.

- The shift degree is $k=2^q$ for the least $q\ge1$ with $(4B)^{(8q+3)/(2^q-1)}\bigl(2(4B)^4\bigr)^{2/(2^q-1)}\le3$ (the shift-degree condition of BGS II evaluated at $4B$). It satisfies $k=O(\log B\,\log\log B)$; at $B=1$ it is $128$.
- The decoupling threshold is $\omega=\min\bigl(\delta,\Gamma/(16(n+1)B)\bigr)/(12(n+1))$.
- The iteration cap is $F=\lceil\log(4\Sigma/\omega)/\log(1/0.8016)\rceil+1$, since each round of the loop decouples or contracts the potential by $1.002(1-\gamma)=0.8016$ at $\gamma=0.2$.
- The small-block solver must have backward error at most $\beta_0=4\Sigma\bigl(R/(16(2k+1)\Sigma)\bigr)^k$, which gives forward error $R=\omega^2/(8080\cdot4\Sigma)$ on its eigenvalues through the [Ostrowski–Elsner matching](/explore/theory/perturbation-theory/#ostrowski-elsner). $R$ is also the radius of the disk samples of `Regularize`. The solver's failure probability must be at most $\varphi_0=\varphi/(12F(n+1))$.

## @analysis Shape of the guarantee

In both models the conclusion has the same form. Except with probability $\varphi$ over the tape, the run sets the failure word to $0$, writes only the matrix, the accumulator and the failure word, and stores an upper triangular $\widehat{\mathbf{T}}$ and a $\widehat{\mathbf{U}}$ such that, for an exact unitary $\mathbf{W}$ and some $\|\mathbf{E}\|_2\le\delta$,

$$\widehat{\mathbf{T}}=\mathbf{W}^{\mathsf{H}}(\mathbf{H}+\mathbf{E})\mathbf{W},\qquad\|\widehat{\mathbf{U}}-\mathbf{U}_0\mathbf{W}\|_2\le\bigl((1+24u)^{R_{\mathrm{rot}}}-1\bigr)\|\mathbf{U}_0\|_2.$$

Here $R_{\mathrm{rot}}$ counts the rotations and rotation-equivalents accumulated on $\widehat{\mathbf{U}}$:

$$R_{\mathrm{rot}}=2(n+1)\bigl(F(k+1+n_p)\,k(n+1)+2k(k+2)\bigr)+(n+1)R_L,$$

where $R_L$ is the corresponding count of one call of the small-block solver. The guarantee is a backward error; a forward error for the eigenvalues needs a separate perturbation bound.

## @contract

{{ generated:arithmetic-model-selector }}

Both models have the same machine: the standard model with unit roundoff $u$ and no overflow or underflow, exact natural literals up to $n+1$, exact index operations and comparisons. The disk sampler is exact: it reads a radius $R$ and two entries $(t_0,t_1)$ of a uniform stream and writes $R\sqrt{t_0}\,e^{2\pi i t_1}$. The interpretation is measurable and reads the tape only in the windows of its calls.

::: model any-small-block
**The small-block solver is a routine parameter `L`.** The program is `roundedShQRWith L`, and `roundedShQRSchurWith L` is the same program with the threshold as its first parameter word. The solver's contract (`RandomSchurLeafContract`) is a hypothesis: on every block $\mathbf{B}$ of order $d\le\min(k,n+1)$ with $\|\mathbf{B}\|_2\le4\Sigma$, reading twelve parameter words, it writes only the block and its accumulator and, except with probability $\varphi_L$, stores an upper triangular $\mathbf{T}_b$ and an accumulator $\mathbf{U}_b$ with

$$\mathbf{T}_b=\mathbf{V}_b^{\mathsf{H}}(\mathbf{B}+\mathbf{F})\mathbf{V}_b,\qquad\|\mathbf{F}\|_2\le\beta_L,\qquad\|\mathbf{U}_b-\mathbf{V}_b\|_2\le\varepsilon_L$$

for an exact unitary $\mathbf{V}_b$. The theorem assumes

$$0\le\beta_L\le\beta_0,\qquad0\le\varphi_L\le\varphi_0,\qquad0\le\varepsilon_L\le(1+24u)^{R_L}-1.$$

Any routine that meets this contract can be used, with its own $R_L$. The [BGS III program](/explore/algorithms/inverse-iteration/implementations/small-eig/) is one, and that instance is the other model of this page.

**Precision.** $u\le u_{\mathrm{ShQR}}$ (`uShQR`, the minimum of four named per-block terms) and $u\le u_{\mathrm{replay}}$ (`uShQRSchurReplay` at $R_L$), which keeps the replays, the leaf products and the leaf accumulators within a quarter of the error budget. The first term satisfies

$$\log_2\frac1{u_{\mathrm{ShQR}}}\le63\,k\log_2Y,\qquad Y=\frac{4(n+1)B\Sigma^2}{\delta\min(\Gamma,\Sigma)\varphi}.$$

The library states this with existential constants (`logb_inv_uShQR_le`); its proof takes $c_1=63$ and $c_2=0$. The replay term is the explicit quotient of the error budget by $16(n+1)\bigl(78\,n_sw+8(n+1)(k+2)+54R_L\bigr)\Sigma$, with $n_s=F(k+1+n_p)$ log slots of $w=k(n+1)$ entries.
::: end-model

::: model bgs-iii-program
**The small-block solver is the BGS III program.** The leaf and `Regularize` run the fixed program `smallEigProg` of [randomized shifted inverse iteration (BGS III)](/explore/algorithms/inverse-iteration/implementations/small-eig/) on the block. The operation model has no eigenvalue kernel. Its primitives are scalar arithmetic, index operations, comparisons, draws that store a tape entry, and the exact polar disk sampler. The tape has a second stream, $s_G$, with the standard real Gaussian law, from which the solver draws its Gaussian perturbations and directions. Twelve parameter words of the solver follow those of shifted QR, chosen for blocks of order at most $k$, norm at most $4\Sigma$, forward error $R$ and failure $\varphi_0$. Its rotation count is $R_L=k^2+2(k+1)\bigl((T+k)k+6\bigr)$ (`smallEigLeafRotations`).

The probability bounds of the solver need tails for the eigenvalue gap and the eigenvector condition number of a Ginibre perturbation $\mathbf{M}+\gamma n^{-1/2}\mathbf{G}$. The general theorems take them as hypotheses on two tail records. The library proves the records $(2048e,11/3,2/3,2)$ for the gap and $(128e,3,2,2)$ for the condition number, so the unconditional theorems below have no such hypothesis. See [pseudospectral shattering](/explore/theory/pseudospectral-shattering/).

**Precision.** $u\le u_0=\min(u_{\mathrm{ShQR}},u^{\mathrm{fwd}}_{\mathrm{SmallEig}},1/100,u_{\mathrm{replay}})$ (`uShQRSchur`), with the second term taken at the parameters above and the replay term at the $R_L$ above. For fixed tail records there are constants $e_1,e_2,e_3$ such that the first two terms, whose minimum is `uShQRSmallEig`, satisfy

$$\log_2\frac1{\min(u_{\mathrm{ShQR}},u^{\mathrm{fwd}}_{\mathrm{SmallEig}})}\le e_1k\log_2Y+e_2k^2\log_2^2Y+e_3,\qquad Y=\frac{4(n+1)B\Sigma^2}{\delta\min(\Gamma,\Sigma)\varphi}.$$

The constants are not stated in closed form (`logb_inv_uShQRSmallEig_le`). With $k=O(\log B\log\log B)$ this is $O(\log^4Y)$ bits, up to a factor $(\log\log Y)^2$. The library has no separate bit bound for the replay term at this level. [BGS + Dense Schur (end-to-end)](/explore/algorithms/qr-iteration/implementations/dense-schur/) bounds its entire threshold, replay term included.
::: end-model

## @resources

The work of a certificate counts instructions: every scalar operation, comparison, index operation, draw, address computation, loop control and allocation costs one unit of work and span. The bounds hold on every tape and every admitted input; they are read off the fixed program. The supplied buffers hold $2(n+1)^2+1+n_p+2(n+1)^2+1$ words. The main theorem gives separate bounds for peak scratch and caller-owned storage.

::: model any-small-block
The cost of the program depends on the solver `L`, and the library has no certificate for a general `L` at this level. [BGS + Dense Schur (end-to-end)](/explore/algorithms/qr-iteration/implementations/dense-schur/#swappable-stages) describes how a swapped stage swaps its cost term in the pipeline's certificate.
::: end-model

::: model bgs-iii-program
{{ statement:nlalib-shiftedqr-shqrsmalleigalgorithm-dfd2780d }}

The cap $T$ is the largest loop count of the solver, a logarithm of $k\Sigma/(\delta\varphi)$ up to constants. The monomial is an envelope of the paper's count of order $n^4+n^3\log^2$, not its shape.
::: end-model

## @results

::: model any-small-block
{{ statement:shifted-qr-rounded-schur-any-leaf }}

{{ statement:nlalib-shiftedqr-roundedshqrwith-measurereal-not-spectrum-le }}

With a solver that completes on every tape, the program terminates on every tape, with no rounding model (`roundedShQRWith_terminates`).
::: end-model

::: model bgs-iii-program
{{ statement:nlalib-shiftedqr-roundedshqrschur-measurereal-not-schur-le }}

This statement keeps the tail records as hypotheses, and the proved records `ginibreGapTail` and `ginibreConditionTail` satisfy them. The corollaries below are stated at those records.

{{ statement:shifted-qr-rounded-small-eig-backward-error }}

The general form, `roundedShQRSmallEig_measureReal_not_spectrum_le`, takes the gap and condition tails as hypotheses on records $c_1,c_2$, so that other records can be used. The run terminates on every tape (`roundedShQRSmallEig_terminates`), with no unit roundoff, class or random-matrix hypothesis.

{{ statement:shifted-qr-rounded-small-eig-certificate-accuracy }}

The accepted output of this certificate is the eigenvalue statement. The Schur statement is the theorem on the program above; [BGS + Dense Schur (end-to-end)](/explore/algorithms/qr-iteration/implementations/dense-schur/#certificate) states the Schur form on one counted run.
::: end-model

## @coverage

- The formulas of the per-block precision terms of $u_{\mathrm{ShQR}}$ of $u^{\mathrm{fwd}}_{\mathrm{SmallEig}}$ and of $u_{\mathrm{replay}}$, and the deflation threshold words $t$ and $t_L$. The page gives the bit counts instead.
- Closed bounds for the instruction budget, the scratch and the resident memory.
- The relative-error forms (`roundedShQRSmallEig_relative` and its unconditional form) and the Hermitian corollaries at $B=1$, $k=128$ (`roundedShQRSmallEig_hermitian` and its unconditional form). They are in the Library.
- A bit-operation count. The work counts instructions of unit cost; it gives no bit costs for arithmetic or sampling.
- A Hessenberg reduction of a general input: this program starts from an upper Hessenberg matrix. [BGS + Dense Schur (end-to-end)](/explore/algorithms/qr-iteration/implementations/dense-schur/) adds it.

## @background

{{ generated:mathematical-method }}
