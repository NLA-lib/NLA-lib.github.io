---
uid: 11fea5a1-fae2-58a3-9310-ed5b3959fa29
kind: implementation
id: batched-reorthogonalization
algorithm: conjugate-gradient
title: Fully reorthogonalized CG with a matrix oracle
summary: Project each updated residual against the retained history.
status: ready
order: 8
requires_certificate: NLAlib.Krylov.Oracle.reorthCG_oracleCost
implementation_declarations:
- NLAlib.Krylov.Oracle.reorthCG
- NLAlib.Krylov.CG.Reorth.solveRoutine
- NLAlib.Krylov.CG.Reorth.solve
- NLAlib.Krylov.CG.Reorth.round
- NLAlib.Ops.SingletonOracle.table
- NLAlib.Ops.BatchedOperatorOp.matvec
- NLAlib.Ops.SingletonOracle.column
- NLAlib.Krylov.Oracle.reorthCGZero
- NLAlib.Krylov.CG.Reorth.zeroStartRoutine
arithmetic_models:
- id: exact
  custom_model: true
  title: Exact real arithmetic with batched matrix access
  guarantees: The [spectral oracle model](/explore/library/declarations/NLAlib.Ops.RealKernels.denseSpectralOracle/) supplies exact scalar operations, vector kernels and comparisons. The solver can read $\mathbf{A}$ only by submitting a block.
---

::: implementation
schema: implementation/v1
id: batched-reorthogonalization-execution
label: Main theorem
title: Fully reorthogonalized CG with a matrix oracle
procedure:
  input:
  - name: $\mathbf{A}$
    type: Hidden real $n\times n$ matrix
  - name: $\mathbf{b}$
    type: Input vector in $\mathbb{R}^n$
  - name: $\mathbf{x}_0$
    type: Initial iterate in the solution buffer, omitted by the zero-start routine
  - name: $k$
    type: Iteration cap
  output:
  - name: $\mathbf{x},\mathbf{r},\mathbf{p}$
    type: Solution iterate, residual and search direction in $\mathbb{R}^n$
  algorithm: |-
    Compute $\mathbf{r}_0=\mathbf{b}-\mathbf{A}\mathbf{x}_0$. The zero-start entry point fills $\mathbf{x}_0$ with zeros and uses the same initializer.

    Save each active residual, query $\mathbf{A}\mathbf{p}$, and update the iterate and residual. Remove the components along the saved residuals before computing the next direction. Stop when the residual vanishes.
  algorithm_sources:
  - decl:NLAlib.Krylov.Oracle.reorthCG
  - decl:NLAlib.Krylov.CG.Reorth.solveRoutine
  - decl:NLAlib.Krylov.CG.Reorth.solve
  - decl:NLAlib.Krylov.CG.Reorth.round
  - decl:NLAlib.Ops.SingletonOracle.table
  - decl:NLAlib.Ops.BatchedOperatorOp.matvec
  - decl:NLAlib.Ops.SingletonOracle.column
  - decl:NLAlib.Krylov.Oracle.reorthCGZero
  - decl:NLAlib.Krylov.CG.Reorth.zeroStartRoutine
models:
  exact:
    contract:
      model_note: The [spectral oracle model](/explore/library/declarations/NLAlib.Ops.RealKernels.denseSpectralOracle/)
        supplies exact scalar operations, vector kernels and comparisons. The solver can read $\mathbf{A}$ only by submitting
        a block.
      model_definition: |-
        One forward batch of width $w$ costs one pass and $w$ products. A vector occupies a block of width one. Every recurrence uses local scalar and BLAS operations. No spectral operation is called.

        For local arithmetic, charge $2n$ for a dot product or an axpy, $n$ for reciprocal scaling and one for negation, division or square root. Exclude copies, tests, constants and work inside oracle calls. The counts are upper bounds at the cap. Early termination can save passes and local work.
    work:
      cost: Each round costs $14n+3$ before history projections. Each of at most $k(k+1)/2$ projections adds two dots,
        a division, a negation and an axpy.
      operations:
      - name: Passes
        count: $k+1$
        guarantee: One for initialization and one per executed round.
      - name: Forward products
        count: $k+1$
        guarantee: Each request to $\mathbf{A}$ has width one.
      - name: Adjoint products
        count: $0$
        guarantee: Only forward batches are requested.
      - name: Local arithmetic
        count: $4n+k(14n+3)+\frac{k(k+1)}{2}(6n+2)$
        guarantee: Each round costs $14n+3$ before history projections. Each of at most $k(k+1)/2$ projections adds two
          dots, a division, a negation and an axpy.
    space:
      storage:
      - name: Output entries
        count: $3n$
        details: Caller-owned real entries.
      - name: Peak scratch entries
        count: $nk+2n+7$
        details: Upper bound for explicit temporary storage.
      memory_notes: The caller supplies separate state buffers. The scratch bound excludes primitive workspace and the
        returned arrays. The solver reserves $nk$ entries for residual history.
    evidence:
      cost_sources:
      - decl:NLAlib.Ops.BatchedOperatorOp.matvec_oracleCost
      - decl:NLAlib.Krylov.Oracle.reorthCG_oracleCost
      - decl:NLAlib.Krylov.CG.Reorth.solveCount
      - decl:NLAlib.Krylov.CG.Reorth.solvePeak
      - decl:NLAlib.Ops.SingletonOracle.count_le
      - decl:NLAlib.Ops.SingletonOracle.peak_le
      - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
      - decl:NLAlib.Krylov.Oracle.reorthCGZero_oracleCost
      - decl:NLAlib.Ops.exec_within
    result:
      assumptions: Assume $\mathbf{A}$ is symmetric positive definite and all operations are exact. Any cap is allowed,
        including zero.
      accuracy: The output is the exact CG state after $\min(k,g)$ rounds, where $g$ is the Krylov grade at the initial
        residual.
      sources:
      - decl:NLAlib.Ops.BatchedOperatorOp.matvec_meets
      - decl:NLAlib.Krylov.Oracle.reorthCG_meets
      - decl:NLAlib.Krylov.CG.Reorth.solveSpec
      - decl:NLAlib.Krylov.Oracle.local_of_contracts
      - decl:NLAlib.Ops.SingletonOracle.matvec
      - decl:NLAlib.Krylov.Oracle.reorthCGZero_meets
::: end-implementation

{{ generated:implementation-source }}
