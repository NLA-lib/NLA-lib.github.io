---
uid: a9a7896a-65d9-5f54-9cef-c1ae09459adc
kind: implementation
id: dense-eigendecomposition
algorithm: qr-iteration
title: Dense eigendecomposition with Schur vectors
summary: Compute eigenvalues and eigenvectors of a general dense matrix by combining dense Schur with guarded triangular solves.
status: ready
sections_collapsed: true
library_algorithm: dense-eigendecomposition
library_results: false
arithmetic_models:
- id: bgs-iii-program
  custom_model: true
  guarantees: >-
    Scalar instructions obey standard relative rounding with unit roundoff $u$. The admitted bounded indices and comparisons are exact. The BGS III small-block program reads its prescribed independent random streams. [Model and bounds](/explore/algorithms/qr-iteration/implementations/dense-schur/?model=bgs-iii-program#section-model-of-arithmetic)
  arithmetic: standard
  program: bgs-iii-small-block
---

::: implementation
schema: implementation/v1
id: dense-eigenvectors
label: Main theorem
title: Dense eigendecomposition with a residual bound
procedure:
  input:
  - name: $\mathbf{A}$
    type: Dense complex matrix of order $N=n+1$
  - name: $\delta$
    type: Relative tolerance, $0<\delta\le1$
  - name: $\varphi$
    type: Failure budget, $0<\varphi\le1$
  - name: Parameters
    type: $n_r$ regularization, $n_q$ QR and $n_e$ eigenvector parameter words, with shift degree $k$, outer cap $F$
      and small-block cap $T$.
  output:
  - name: $\mathbf{T}$
    type: Schur factor in the overwritten matrix
    details: Its diagonal defines the diagonal matrix $\mathbf{D}$.
  - name: Accumulator
    type: Separate Schur-vector buffer
  - name: $\mathbf{V}$
    type: Eigenvector matrix in its own buffer
  - name: Status
    type: One flag word
  algorithm: |-
    1. Run the regularized dense Schur solver with its BGS III small-block routine to obtain the triangular factor $\mathbf{T}$, accumulator $\mathbf{U}$ and status.
    2. In the eigenvector stage compute the Frobenius norm of $\mathbf{T}$. If it is zero, copy $\mathbf{U}$ to $\mathbf{V}$.
    3. Otherwise, for each diagonal entry $t_{jj}$, compute its triangular eigenvector by guarded back substitution with the prescribed pivot floor and normalize the resulting column. Multiply the matrix of these columns by $\mathbf{U}$ to obtain $\mathbf{V}$.
  algorithm_sources:
  - decl:NLAlib.Schur.denseEig
  - decl:NLAlib.Schur.triEigvecStage
models:
  bgs-iii-program:
    contract:
      model_note: This program uses the SmallEig scalar/index model with tape reads and a unit-price polar-disk sampler.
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
        - name: Scalar arithmetic and words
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
          - name: Index literal
            primitive: index-literal
            count: $\le J$
            unit: calls
            guarantee: Write the admitted dimension as a word.
            contract: true
            work_per_call: 1 op
          - name: Index copy
            primitive: index-copy
            count: $\le J$
            unit: calls
            guarantee: Copy the stored index.
            contract: true
            work_per_call: 1 op
          - name: Index to scalar
            primitive: index-to-scalar
            count: $\le J$
            unit: calls
            guarantee: Convert a bounded dimension to a scalar word.
            contract: true
            work_per_call: 1 op
          - name: Less than
            primitive: less-than
            count: $\le J$
            unit: calls
            guarantee: Compare two decoded words using $<$.
            contract: true
            work_per_call: 1 op
          - name: Less than or equal
            primitive: less-than-or-equal
            count: $\le J$
            unit: calls
            guarantee: Compare two decoded words using $\le$.
            contract: true
            work_per_call: 1 op
          - name: Equality
            primitive: equality
            unused: true
            count: $0$
            unit: calls
            guarantee: Test equality of the decoded words.
            contract: true
            work_per_call: 1 op
          - name: Zero test
            primitive: zero-test
            count: $\le J$
            unit: calls
            guarantee: Test equality to zero.
            contract: true
            work_per_call: 1 op
          - name: Positive test
            primitive: positive-test
            count: $\le J$
            unit: calls
            guarantee: Test positivity.
            contract: true
            work_per_call: 1 op
          - name: Read unsigned index
            primitive: read-unsigned-index
            count: $\le J$
            unit: calls
            guarantee: Read a representable nonnegative integer.
            contract: true
            work_per_call: 1 op
          - name: Floor scalar to index
            primitive: floor-scalar-to-index
            unused: true
            count: $0$
            unit: calls
            guarantee: Read the floor of a nonnegative scalar within the admitted range.
            contract: true
            work_per_call: 1 op
        - name: Sampling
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
        - name: Bookkeeping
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
        depends only on $N,\delta,\varphi$. In terms of the stored dimensions, put $J=385382N^3(k+1)^4(n_r+n_q+1)(F+1)(T+1)^2+10000N^3+128$.
        The triangular eigenvector stage contributes at most $10000N^3$ ops and composition adds at most $128$ ops. Each
        listed primitive count is bounded by the same joint instruction budget.
    space:
      peak_memory:
        if_declaration: NLAlib.Schur.denseEig_scratch_le
        present: $O(N^2 L^5(1+\log_2 L)^3)$ real-word cells
        absent: Caller storage plus the static scratch bound of the executed program.
      storage:
      - name: Supplied storage
        count: $6N^2+n_r+n_q+n_e+1$ cells
        details: Three dense complex matrices, the three parameter arrays and one status flag.
      - if_declaration: NLAlib.Schur.denseEig_scratch_le
        present:
          name: Peak scratch
          count: $\le 182N^2(n_q+1)(k+1)^2(F+1)(T+1)$ cells
          details: With the prescribed schedule, the word lists have bounded length, $k+1=O(L(1+\log_2 L))$, $F+1=O(L)$
            and $T+1=O(L^2(1+\log_2 L))$.
    evidence:
      cost_sources:
      - decl:NLAlib.Schur.denseEig_work_le_polylog
      - decl:NLAlib.Schur.denseSchurAt_caps_le
      - decl:NLAlib.Schur.denseEigWork
      - decl:NLAlib.Schur.eigSolverInputWords
      - if_declaration: NLAlib.Schur.denseEig_scratch_le
        present: decl:NLAlib.Schur.denseEig_scratch_le
    result:
      assumptions: Use the admitted size and parameter schedule, standard rounding with exact bounded indices and comparisons,
        and $u\le u_E$ as defined by the solver. The measurable operations read only their assigned tape windows, with
        independent uniform and Gaussian draws on the prescribed streams.
      accuracy: |-
        With probability at least $1-\varphi$, the flag is zero and $\mathbf{V}$ is invertible. The stored pair satisfies
        $$\|\mathbf{A}\mathbf{V}-\mathbf{V}\mathbf{D}\|_2\le\delta\|\mathbf{A}\|_2\|\mathbf{V}\|_2,\qquad \|\mathbf{V}\mathbf{D}\mathbf{V}^{-1}-\mathbf{A}\|_2\le\delta\|\mathbf{A}\|_2.$$
        The condition number is at most $2\sqrt N B$ and the reported eigenvalues have gaps at least $\Gamma\|\mathbf{A}\|_2/4$, with $B,\Gamma$ from the regularization schedule.
      finite_execution:
        source: decl:NLAlib.Ops.RandomizedClaim.holds_finite
        statement: Fix the input and machine limits before sampling. The backend must pass index and word admission,
          have room for the certified resident payload and unit-cost instruction budget, and satisfy the claim's arithmetic
          and interpretation hypotheses. Its finite primitive contracts must hold on every tape of the specified law.
          With probability at least $1-\varphi$ the bounded execution meets its resource and write limits and returns
          eigenvectors and eigenvalues satisfying these residual, conditioning and separation bounds. [Randomized claim](/explore/library/declarations/NLAlib.Schur.denseEigClaim/)
      sources:
      - decl:NLAlib.Schur.denseEigAlgorithm
      - decl:NLAlib.Schur.denseEigClaim
      - decl:NLAlib.Schur.denseEig_algorithm_measureReal_not_accepts_le
::: end-implementation

## @analysis Related statements

{{ statement:entry-62747732-0492-51d7-8d9a-8add091ef4b9 }}

{{ statement:entry-711f7aa0-b0e8-5381-8ba3-f9b112b49525 }}

## @background

{{ generated:mathematical-method }}
