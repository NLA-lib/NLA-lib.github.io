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
  custom_model: true
  guarantees: >-
    Scalar instructions obey standard relative rounding with unit roundoff $u$. The admitted bounded indices and comparisons are exact. The BGS III small-block program reads its prescribed independent random streams. [Model and bounds](#section-model-of-arithmetic)
  arithmetic: standard
  program: bgs-iii-small-block
- id: any-small-block
  custom_model: true
  guarantees: >-
    Scalar instructions obey standard relative rounding with unit roundoff $u$. The admitted bounded indices and comparisons are exact. The supplied small-block solver must meet the backward-error, accumulator and failure-probability bounds of its leaf contract. [Model and bounds](#section-model-of-arithmetic)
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

::: implementation
schema: implementation/v1
id: dense-schur-run
label: Main theorem
title: Dense Schur factorization
procedure:
  input:
  - name: $\mathbf{A}$
    type: Dense complex matrix of order $N=n+1$
  - name: $\delta$
    type: Tolerance, $0<\delta\le1$
  - name: $\varphi$
    type: Failure budget, $0<\varphi\le1$
  - name: Parameters
    type: $n_r$ regularization words and $n_q$ QR words. The dimensions supply shift degree $k$, outer cap $F$ and small-block
      cap $T$.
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
result:
  assumptions: Use standard scalar rounding with exact bounded index operations, measurable tape-local primitives and
    independent uniform/Gaussian streams. The precision threshold and leaf depend on the selected model.
models:
  bgs-iii-program:
    contract:
      model_note: This program uses the SmallEig scalar/index model with tape reads and a unit-price polar-disk sampler.
    procedure:
      algorithm_sources:
      - decl:NLAlib.Schur.denseSchur
    work:
      cost: $L=\log_2(4N/(\delta\varphi))$.
      operation_measure: work
      operations:
      - name: Total work
        total: true
        count: $O(N^3 L^9(1+\log_2 L)^6)$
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
            count: $0$
            unit: calls
            guarantee: Test equality of the decoded words.
            contract: true
            work_per_call: 1 op
            unused: true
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
            count: $0$
            unit: calls
            guarantee: Read the floor of a nonnegative scalar within the admitted range.
            contract: true
            work_per_call: 1 op
            unused: true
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
      work_breakdown_note: Let $L=\log_2(4N/(\delta\varphi))$. For the prescribed parameters the whole-program bound
        depends only on $N,\delta,\varphi$. In terms of the stored dimensions, put $J=385382N^3(k+1)^4(n_r+n_q+1)(F+1)(T+1)^2$.
        The work majorant comprises $120N^2$ for the norm, $201N^2$ for perturbation, $2998N^3$ for Hessenberg reduction,
        $381583N^3(k+1)^4(n_r+n_q+1)(F+1)(T+1)^2$ for the Hessenberg solver and $128(N+1)^2$ for composition. Each listed
        primitive count is bounded by the same joint instruction budget.
    space:
      peak_memory:
        if_declaration: NLAlib.Schur.denseSchur_scratch_le
        present: $O(N^2 L^5(1+\log_2 L)^3)$ real-word cells
        absent: Caller storage plus the static scratch bound of the executed program.
      storage:
      - name: Supplied storage
        count: $4N^2+n_r+n_q+1$ cells
        details: Matrix, accumulator, regularization and QR parameter words, and one status flag.
      - if_declaration: NLAlib.Schur.denseSchur_scratch_le
        present:
          name: Peak scratch
          count: $\le 181N^2(n_q+1)(k+1)^2(F+1)(T+1)$ cells
          details: With the prescribed schedule, the word lists have bounded length, $k+1=O(L(1+\log_2 L))$, $F+1=O(L)$
            and $T+1=O(L^2(1+\log_2 L))$.
    evidence:
      cost_sources:
      - decl:NLAlib.Schur.denseSchur_work_le_polylog
      - decl:NLAlib.Schur.denseSchurAt_caps_le
      - decl:NLAlib.Schur.denseSchurWork
      - decl:NLAlib.Schur.denseSchur_work_le
      - if_declaration: NLAlib.Schur.denseSchur_scratch_le
        present: decl:NLAlib.Schur.denseSchur_scratch_le
    result:
      assumptions: Use the BGS III small-block solver at the scheduled parameters and $u\le u_0(n,\delta,\varphi)$.
      accuracy: On every tape the solver terminates and the orthogonality defect is at most $58Ru\le\delta$, where $R$
        bounds the number of rotations. With probability at least $1-\varphi$ it records flag zero, an upper triangular
        $\widehat{\mathbf{T}}$ and $\|\mathbf{A}-\widehat{\mathbf{U}}\widehat{\mathbf{T}}\widehat{\mathbf{U}}^{\mathsf
        H}\|_2\le\delta\|\mathbf{A}\|_2$.
      finite_execution:
        source: decl:NLAlib.Ops.RandomizedClaim.holds_finite
        statement: Fix the input and machine limits before sampling. The backend must pass index and word admission,
          have room for the certified resident payload and unit-cost instruction budget, and satisfy the claim's arithmetic
          and interpretation hypotheses. Its finite primitive contracts must hold on every tape of the specified law.
          With probability at least $1-\varphi$ the bounded run meets its resource and write limits, records a zero flag,
          and returns the stated Schur factors. [Randomized claim](/explore/library/declarations/NLAlib.Schur.denseSchurClaim/)
      sources:
      - decl:NLAlib.Schur.denseSchurAlgorithm
      - result:dense-schur-certificate-accuracy
      - decl:NLAlib.Schur.denseSchur_terminates
      corollary:
        if_declaration: NLAlib.Schur.denseSchur_originalInput_success
        present:
          title: Original complex input
          source: result:dense-schur-original-input
          statement: |-
            For an original complex matrix $\mathbf{A}$ of order $N\ge1$ and $0<\delta,p\le1$, round each component to nearest at the prescribed input precision. Run the solver at tolerance $\delta/2$ with failure budget $p$. Assume standard relative error, exact dimension literals, independent uniform and Gaussian streams, and the exact polar sampler. With probability at least $1-p$, the counted run returns status zero and upper triangular $\mathbf{T}$ with
            $$
            \|\mathbf{A}-\mathbf{Q}\mathbf{T}\mathbf{Q}^{\mathsf{H}}\|_2\le\delta\|\mathbf{A}\|_2,\qquad
            \|\mathbf{Q}^{\mathsf{H}}\mathbf{Q}-\mathbf{I}\|_2\le\delta.
            $$
            The first inequality includes the initial rounding error. The same event includes the work, span, storage and write bounds.
  any-small-block:
    contract:
      model_note: The supplied small-block solver must satisfy the leaf contract and is counted through its body. Scalar,
        index, sampling, comparison and bookkeeping instructions each cost one op.
    procedure:
      algorithm_sources:
      - decl:NLAlib.Schur.denseSchurWith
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
            count: $\le J$
            unit: calls
            guarantee: Test equality of the decoded words.
            contract: true
            work_per_call: 1 op
          - *id007
          - *id008
          - *id009
          - name: Floor scalar to index
            primitive: floor-scalar-to-index
            count: $\le J$
            unit: calls
            guarantee: Read the floor of a nonnegative scalar within the admitted range.
            contract: true
            work_per_call: 1 op
        - *id010
        - *id011
      work_breakdown_note: Let $J$ be the unit-weight static instruction budget of the selected program after substituting
        the supplied leaf. The leaf contributes the operations of its body, including any calls on smaller blocks. Each
        listed primitive count is bounded by the same joint instruction budget.
    space:
      peak_memory: $\le 4N^2+n_r+n_q+1+S_L$ real-word cells
      storage:
      - name: Supplied storage
        count: $4N^2+n_r+n_q+1$ cells
        details: Matrix, accumulator, regularization and QR parameter words, and one status flag.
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
      assumptions: Supply a leaf meeting the [Schur contract at the required tolerance](?model=any-small-block#section-model-of-arithmetic),
        including its failure and rotation bounds; require $u\le u_{\rm DenseSchurWith}$.
      accuracy: With probability at least $1-\varphi$ the run records flag zero, an upper triangular factor, reconstruction
        error at most $\delta\|\mathbf{A}\|_2$ and orthogonality defect at most $58Ru$, with $R$ evaluated for this leaf.
      sources:
      - result:dense-schur-small-block-oracle
      - decl:NLAlib.Schur.schurPipelineAlgorithm
::: end-implementation

## @procedure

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

## @contract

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

## @resources

Work counts instructions: every scalar operation, comparison, index operation, draw, address computation, loop control and allocation costs one unit of work and span. The bounds hold on every tape. The main theorem gives separate bounds for peak scratch and caller-owned storage.

::: model bgs-iii-program
{{ statement:nlalib-schur-denseschuralgorithm-90192996 }}

The instrumented static count of the program is at most $385382(n+1)^3(k+1)^4(n_r+n_q+1)(F+1)(T+1)^2$ (`denseSchur_work_le`). At the parameters of the solver it is at most $C(n+1)^3L^9(\log_2L+1)^6$ (`denseSchur_work_le_polylog`), with $L$ as above and an absolute constant $C$ that is not stated in closed form.
::: end-model

::: model any-small-block
The library states no closed work bound for a general `L`. The certificate from component data adds the work bound supplied for each stage, as described under [the stages](#swappable-stages).
::: end-model

## @results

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

## @variant The verified solver

::: implementation
schema: implementation/v1
id: verified-schur-run
label: Verified solver
title: One-shot verified Schur factorization
procedure:
  input: Any dense complex matrix $\mathbf{A}$ of order $N=n+1$, tolerance $0<\delta\le1$, failure budget $0<\varphi\le1$
    and the specified parameter words.
  output: The matrix holds $\widehat{\mathbf{T}}$, the accumulator holds $\widehat{\mathbf{U}}$, and one word holds the
    status.
  algorithm: Keep a copy of $\mathbf{A}$, run the dense solver once, zero the strict lower triangle and check the residual
    with a guard for rounding error.
models:
  bgs-iii-program:
    contract:
      model_note: This program uses the SmallEig scalar/index model with tape reads and a unit-price polar-disk sampler.
    procedure:
      algorithm_sources:
      - decl:NLAlib.Schur.verifiedSchur
    work:
      cost: $L=\log_2(4N/(\delta\varphi))$.
      operation_measure: work
      operations:
      - name: Total work
        total: true
        count: $O(N^3 L^9(1+\log_2 L)^6)$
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
            count: $0$
            unit: calls
            guarantee: Test equality of the decoded words.
            contract: true
            work_per_call: 1 op
            unused: true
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
            count: $0$
            unit: calls
            guarantee: Read the floor of a nonnegative scalar within the admitted range.
            contract: true
            work_per_call: 1 op
            unused: true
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
      work_breakdown_note: The inner solve uses $\delta/(16N)$, so its logarithmic parameter is $L+\log_2(16N)=O(L)$.
        Put $J=385382N^3(k+1)^4(n_r+n_q+1)(F+1)(T+1)^2+1619N^3+32N^2+128$. The residual check contributes at most $1619N^3$
        ops. The copy and wrapper contribute at most $32N^2+128$ ops. Each listed primitive count is bounded by the same
        joint instruction budget.
    space:
      peak_memory:
        if_declaration: NLAlib.Schur.verifiedSchur_scratch_le
        present: $O(N^2 L^5(1+\log_2 L)^3)$ real-word cells
        absent: Caller storage plus the static scratch bound of the executed program.
      storage:
      - name: Supplied storage
        count: $4N^2+n_r+n_q+3$ cells
        details: Matrix, accumulator, regularization and QR parameters, two checker parameters, and one status flag.
      - if_declaration: NLAlib.Schur.verifiedSchur_scratch_le
        present:
          name: Peak scratch
          count: $\le 189N^2(n_q+1)(k+1)^2(F+1)(T+1)$ cells
          details: With the prescribed schedule, the word lists have bounded length, $k+1=O(L(1+\log_2 L))$, $F+1=O(L)$
            and $T+1=O(L^2(1+\log_2 L))$.
    evidence:
      cost_sources:
      - decl:NLAlib.Schur.denseSchurAt_caps_le
      - decl:NLAlib.Schur.verifiedSchur_work_le
      - decl:NLAlib.Schur.denseSchur_work_le_polylog
      - decl:NLAlib.Schur.verifiedSchurWork
      - if_declaration: NLAlib.Schur.verifiedSchur_scratch_le
        present: decl:NLAlib.Schur.verifiedSchur_scratch_le
    result:
      assumptions: Use the concrete dense Schur solver at $\delta_{\rm int}=\delta/(16N)$, its uniform and Gaussian streams,
        and $u\le u_{\rm ver}$ including the guard threshold.
      accuracy: On every tape a zero flag certifies an upper triangular factor and residual at most $\delta\|\mathbf{A}\|_2$.
        The orthogonality bound holds on every tape and $\Pr[\mathrm{flag}\ne0]\le\varphi$.
      finite_execution:
        source: decl:NLAlib.Ops.RandomizedClaim.holds_finite
        statement: Fix the input and machine limits before sampling. The backend must pass index and word admission,
          have room for the certified resident payload and unit-cost instruction budget, and satisfy the claim's arithmetic
          and interpretation hypotheses. Its finite primitive contracts must hold on every tape of the specified law.
          With probability at least $1-\varphi$ the bounded run meets its resource and write limits and returns an accepted
          Schur pair with the stated reconstruction and orthogonality bounds. [Randomized claim](/explore/library/declarations/NLAlib.Schur.verifiedSchurClaim/)
      sources:
      - result:verified-schur-every-tape
      - result:verified-schur-failure
      - decl:NLAlib.Schur.verifiedSchurAlgorithm
  any-small-block:
    contract:
      model_note: The supplied small-block solver must satisfy the leaf contract and is counted through its body. Scalar,
        index, sampling, comparison and bookkeeping instructions each cost one op.
    procedure:
      algorithm_sources:
      - decl:NLAlib.Schur.verifiedSchurWith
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
            count: $\le J$
            unit: calls
            guarantee: Test equality of the decoded words.
            contract: true
            work_per_call: 1 op
          - *id007
          - *id008
          - *id009
          - name: Floor scalar to index
            primitive: floor-scalar-to-index
            count: $\le J$
            unit: calls
            guarantee: Read the floor of a nonnegative scalar within the admitted range.
            contract: true
            work_per_call: 1 op
        - *id010
        - *id011
      work_breakdown_note: Let $J$ be the unit-weight static instruction budget of the wrapped solver and checker together.
        The call to the solver is charged through its implementation. Each listed primitive count is bounded by the same
        joint instruction budget.
    space:
      peak_memory: $\le 4N^2+n_r+n_q+3+S_L$ real-word cells
      storage:
      - name: Supplied storage
        count: $4N^2+n_r+n_q+3$ cells
        details: Matrix, accumulator, regularization and QR parameters, two checker parameters, and one status flag.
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
      assumptions: Require a terminating underlying solver satisfying the generic write, accumulator, and probabilistic
        accuracy hypotheses of the checker. A supplied leaf alone does not establish those hypotheses for the full solver.
      accuracy: The residual check gives flag-conditional accuracy; a probabilistically accurate underlying solver passes
        subject to the checker’s bounds.
      sources:
      - decl:NLAlib.Schur.verifiedSchurWith_writes
      - decl:NLAlib.Schur.verifiedSchurWith_measureReal_not_flag_le
::: end-implementation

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

## @coverage

- A bit bound for the verified threshold $u_{\mathrm{ver}}$; the bit bound above is for $u_0$.
- The formulas of the terms of the precision threshold $u_0$ that come from the regularizer, the core and the small-block solver, and of the parameter words.
- Closed bounds for the instruction budget, the scratch and the resident memory.
- A bit-operation count. The work counts instructions of unit cost; it gives no bit costs for arithmetic or sampling.
- A rounded Gaussian or disk sampler: the drawn values are exact.

## @background

{{ generated:mathematical-method }}
