---
uid: 23322f24-5357-53be-901e-cc9acfe0ac9c
kind: implementation
id: shifted-qr
algorithm: qr-iteration
title: Exact Hessenberg shifted QR (BGS I)
order: 1
summary: Computes eigenvalues of a separated, diagonalizable Hessenberg matrix in exact arithmetic. Ritz candidates and terminal eigenvalues come from two local spectral primitives.
status: ready
sections_collapsed: true
library_algorithm: shifted-qr
library_results: false
arithmetic_models:
- id: exact
  analyses: [qr-iteration/bounds]
  custom_model: true
  guarantees: >-
    Scalar arithmetic is exact. The supplied Ritz and local eigenvalue routines meet the contracts at the prescribed tolerances. [Ritz and local eigenvalue contracts](#section-operation-model-and-spectral-primitives)
  arithmetic: exact
search_aliases:
- Exact arithmetic (BGS I)
- Exact shifted QR solver
source_guides:
- docs/algorithms/Shifted-QR.md
---

Given an upper Hessenberg matrix with separated eigenvalues and bounded eigenvector conditioning, BGS I computes the eigenvalues of a nearby matrix, with multiplicity. The same run gives a directed forward-error bound for each computed eigenvalue.

[Input assumptions](#section-input-assumptions) · [Error guarantees](#section-output-guarantees) · [Cost and storage](#section-cost-and-storage)

::: implementation
schema: implementation/v1
id: exact-deflation
label: Main theorem
title: Exact shifted QR through deflation
procedure:
  input:
  - name: $\mathbf{H}$
    type: Complex upper Hessenberg matrix of order $N$
  - name: Parameters
    type: Five stored reals $[B,\theta,\alpha,\gamma,\delta]$ for conditioning, Ritz optimality, promising shifts, contraction
      and tolerance.
  - name: Integer sizes
    type: Order $N$, depth $m$, shift degree $k=2^m$, iteration cap $F$, and grid cap $M$.
  - name: Output storage
    type: Space for $N$ complex values
  output:
  - name: Eigenvalues
    type: Initialized list of $N$ complex outputs, counted with multiplicity
  algorithm: |-
    Obtain Ritz candidates, test shifted steps, search exceptional shifts when necessary and split at a small subdiagonal entry. Use the local eigensolver on terminal blocks.

    ```text
    put the full matrix block on the worklist
    while a block remains:
        if its order is at most k:
            call smallEig and store every eigenvalue, with multiplicity
        otherwise:
            scan for a subdiagonal coupling of magnitude at most tau
            while no split is found and the iteration budget remains:
                obtain k Ritz candidates for the trailing block
                try repeated shifted QR steps with each candidate
                if none passes the decoupling or contraction test:
                    select a promising candidate using inverse-row norms
                    try it, then stream the exceptional-shift grid
                retain the selected QR result and scan again
            split at the detected coupling and enqueue the children
    ```
  algorithm_sources:
  - decl:NLAlib.ShiftedQR.deflationProgram
  - decl:NLAlib.ShiftedQR.scalarDecouple
models:
  exact:
    contract:
      model_note: Unit-cost scalar, index, comparison and control instructions. The Ritz and local eigenvalue kernels
        have separate user-supplied prices.
    work:
      cost: $b=N+m+k+F+M+1$. $K(s)$ bounds the price of either spectral kernel through dimension $s$.
      operation_measure: work
      operations:
      - name: Total work
        total: true
        count: $O(b^{14}[1+K(b^5)])$
        unit: ops
        guarantee: Whole-program work on each execution.
        operations:
        - name: Ritz candidate selection
          primitive: ritz-selection
          charge: kernel
          count: $\sum_{d,k} c_{d,k}$
          unit: calls
          guarantee: Return the requested candidates satisfying the prescribed optimality condition on the trailing block.
          contract: true
          calls:
            shape: An order-$d$ Hessenberg matrix and requested degree $k$.
            multiplicity: $c_{d,k}$ counts visits with this shape, with $\sum_{d,k}c_{d,k}\le J$.
            price: $T_{\rm Ritz}(d,k)$ ops.
            aggregate_work: $\sum_{d,k}c_{d,k}T_{\rm Ritz}(d,k)$ ops.
        - name: Terminal eigenvalues
          primitive: terminal-eigenvalues
          charge: kernel
          count: $\sum_d e_d$
          unit: calls
          guarantee: Return the spectrum of the supplied block, with algebraic multiplicity.
          contract: true
          calls:
            shape: A complex $d\times d$ terminal block, with $d\le k$.
            multiplicity: $e_d$ counts terminal calls of order $d$, with $\sum_d e_d\le J$.
            price: $T_{\rm eig}(d)$ ops.
            aggregate_work: $\sum_d e_d T_{\rm eig}(d)$ ops.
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
            guarantee: For $t=x+y$, return $t$.
            contract: true
            work_per_call: 1 op
          - name: Subtraction
            primitive: subtraction
            count: $\le J$
            unit: calls
            guarantee: For $t=x-y$, return $t$.
            contract: true
            work_per_call: 1 op
          - name: Multiplication
            primitive: multiplication
            count: $\le J$
            unit: calls
            guarantee: For $t=xy$, return $t$.
            contract: true
            work_per_call: 1 op
          - name: Division
            primitive: division
            count: $\le J$
            unit: calls
            guarantee: For $t=x/y$ with a nonzero divisor, return $t$.
            contract: true
            work_per_call: 1 op
          - name: Square root
            primitive: square-root
            count: $\le J$
            unit: calls
            guarantee: For $t=\sqrt{x}$ with $x\ge0$, return $t$.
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
            guarantee: Return the exact rational literal.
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
            unused: true
            count: $0$
            unit: calls
            guarantee: Convert a bounded dimension to a scalar word.
            contract: true
            work_per_call: 1 op
          - name: Less than
            primitive: less-than
            unused: true
            count: $0$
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
      work_breakdown_note:
        if_declaration: NLAlib.ShiftedQR.exactDeflation_unitInstructionBound
        present: Put $b=N+m+k+F+M+1$ and $J=17205b^{14}$. The kernel-price envelope $K(s)$ is the maximum price for either
          spectral primitive over dimension lists of length at most two with entries at most $s$. The verified weighted
          bound is $J[1+K(b^5)]$ ops. The shape counts below use the independent unit-price bound $J$. Each listed primitive
          count is bounded by the same joint instruction budget.
        absent: The weighted work bound is $17205b^{14}[1+K(b^5)]$ ops. Pricing both spectral kernels at one op gives
          the joint instruction bound $J=34410b^{14}$.
    space:
      peak_memory:
        if_declaration: NLAlib.ShiftedQR.exactDeflation_scratch_le
        present: $\le 2N^2+2N+5+102N^2(k+1)+E$ real-word cells
        absent: Caller storage plus the static scratch bound of the executed program.
      storage:
      - name: Supplied storage
        count: $2N^2+2N+5$ cells
        details: Complex matrix, five parameter words and the complex eigenvalue output.
      - if_declaration: NLAlib.ShiftedQR.exactDeflation_scratch_le
        present:
          name: Peak scratch
          count: $\le 102N^2(k+1)+E$ cells
          details: The program scopes its temporary matrices. $E$ bounds private workspace for any supported spectral
            call at its actual dimensions. Only one such call is active.
    evidence:
      cost_sources:
      - decl:NLAlib.ShiftedQR.exactPolynomialWork_eq
      - if_declaration: NLAlib.ShiftedQR.exactDeflation_scratch_le
        present: decl:NLAlib.ShiftedQR.exactDeflation_scratch_le
    result:
      assumptions: Assume the [admitted input inequalities](#section-input-assumptions) on conditioning, separation,
        tolerance, shift degree $k=2^m$, loop cap $F$ and grid size $M$. The model provides exact scalar operations,
        Ritz and local eigenvalue contracts, with priced work and workspace.
      accuracy: The output is the spectrum of $\mathbf{H}+\mathbf{E}$ with $\|\mathbf{E}\|_2\le(N-1)\delta\|\mathbf{H}\|_{\rm
        F}$. Each output is within $B(N-1)\delta\|\mathbf{H}\|_{\rm F}/2$ of some input eigenvalue (a directed forward
        bound).
      finite_execution:
        source: decl:NLAlib.ShiftedQR.countedDeflationAlgorithm_work_le_and_forwardOutput
        statement: For a bounded machine, the exact primitive contracts must also hold for finite execution. The input
          must pass index and word admission, and the certified payload and unit instruction budgets must fit. Under
          those launch conditions the finite executor returns the same backward and forward guarantees, with the resident
          payload, work and span bounded on that execution.
      sources:
      - if_declaration: NLAlib.ShiftedQR.exactDeflation_unitInstructionBound
        present: decl:NLAlib.ShiftedQR.exactDeflation_unitInstructionBound
      - decl:NLAlib.ShiftedQR.countedDeflationAlgorithm
      - decl:NLAlib.ShiftedQR.forwardDeflationAlgorithm
::: end-implementation

## @procedure

Complex entries are stored as adjacent real and imaginary words, by columns. For matrix order $N$, shift degree $k=2^m$, and tolerance $\delta$, the solver computes $\tau=\delta\|\mathbf{H}\|_{\mathrm F}$ from its input and processes active diagonal blocks.

The input assumptions ensure that a required split is found within the budget. Splitting logically discards a small coupling; the backward-error witness accounts for it. The program retains that entry's physical words in the matrix arena.

Zero input pairs produce identity Givens rotations. Inverse-row solves test pivots and return either the inverse-row result or a singularity flag. The enclosing strategy handles these cases; the theorem does not assume a successful run or that all candidate shifts are nonsingular.

## @contract

{{ generated:arithmetic-model-selector }}

## @analysis Operation model and spectral primitives

The exact operation model includes real scalar arithmetic, square root, copies, comparisons, dimension literals, and bounded natural-index conversion. It also includes these two operations:

| Primitive | Required guarantee | Use in the solver |
| --- | --- | --- |
| `ritz` | Return $k$ complex candidates satisfying the stated $\theta$-optimal Ritz condition for admissible Hessenberg inputs | Shift selection; the reference routine uses exact eigenvalues of the trailing $k\times k$ block |
| `smallEig` | Return every eigenvalue of the supplied block, with algebraic multiplicity | Terminal blocks of order at most $k$ |

Every spectral problem used by the full driver has order at most $k$. The `ritz` interface receives the active matrix and requested degree; the reference routine extracts its trailing block. Neither primitive supplies a completed QR step, a successful search, or a deflation result. Primitive work and workspace are explicit operation-model parameters.

{{ statement:nlalib-shiftedqr-kernelroutines-a68765a4 }}

## @analysis Input assumptions

The caller supplies a complex upper Hessenberg matrix, parameter words $[B,\theta,\alpha,\gamma,\delta]$, and output capacity. Initial reduction to Hessenberg form is outside this program.

| Assumption | Meaning |
| --- | --- |
| Diagonalization $\mathbf{H}\mathbf{V}=\mathbf{V}\operatorname{diag}(d)$ with invertible $\mathbf{V}$ and $2\kappa(\mathbf{V})\le B$ | Bounds eigenvector conditioning, with room for perturbations during deflation |
| $g>0$ and $|d_i-d_j|\ge g$ for $i\ne j$ | Provides eigenvalue separation |
| $m\ge1$, $k=2^m$, $\theta,\alpha\ge1$, and $B^{4m}\le\alpha^k$ | Sets the shift degree and search factors |
| $0<\gamma<1$ and $\delta>0$ | Sets contraction and tolerance |
| $(N-1)\tau\le g/(8NB)$ and $(N-1)\tau\le\|\mathbf{H}\|_2$ | Controls accumulated deflation perturbations |
| Sufficient iteration budget $F$ and the prescribed grid size $M$ | Makes the capped search find a split |

The exact budget and grid inequalities, along with storage-shape conditions, are in the source guide and the full solver interface below. These are mathematical input assumptions, rather than assumptions about execution succeeding.

## @analysis Output guarantees

{{ statement:nlalib-shiftedqr-forwarddeflationalgorithm-3677cbb0 }}

## @analysis Cost and storage

{{ statement:nlalib-shiftedqr-counteddeflationalgorithm-aaf66e60 }}

Instruction counts, scratch, and resident memory retain the detailed program-manifest bounds. Scratch includes declared primitive workspace; resident payload also includes the supplied $2N^2+5+2N$ real-word cells. Scoped buffers are released and the tape position is unchanged.

Some useful component scratch bounds, excluding caller-owned inputs and outputs, are:

| Component | Stored real-word scratch |
| --- | ---: |
| One shifted step | $2N^2+14$ |
| Repeated shifts or a stored shift list | $4N^2+14$ |
| Streaming exceptional-shift search | $4N^2+14$ |

Primitive workspace is accounted for separately by the model and included in the full certificate. These component bounds are not a storage formula for the complete worklist.

## @analysis Full solver interface

{{ statement:nlalib-shiftedqr-exactdeflationalgorithm-80c3e8b3 }}

## @analysis Step interface

{{ statement:nlalib-shiftedqr-stepalgorithm-0dbb2cc9 }}

## @guide

{{ generated:source-guides }}

## @background

{{ generated:mathematical-method }}
