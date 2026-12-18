---
uid: 4c3b5ada-c2cb-504a-bfd4-ecb42b26f266
kind: implementation
id: batched-fixed
algorithm: conjugate-gradient
title: Fixed-horizon CG with a matrix oracle
summary: Run a prescribed number of CG rounds within the Krylov grade.
status: ready
order: 7
requires_certificate: NLAlib.Krylov.Oracle.fixedCG_oracleCost
implementation_declarations:
- NLAlib.Krylov.Oracle.fixedCG
- NLAlib.Krylov.CG.HSCG.solveRoutine
- NLAlib.Krylov.CG.HSCG.solve
- NLAlib.Krylov.CG.HSCG.step
- NLAlib.Ops.SingletonOracle.table
- NLAlib.Ops.BatchedOperatorOp.matvec
- NLAlib.Ops.SingletonOracle.column
- NLAlib.Krylov.Oracle.fixedCGZero
- NLAlib.Krylov.CG.HSCG.zeroStartRoutine
arithmetic_models:
- id: exact
  custom_model: true
  title: Exact real arithmetic with batched matrix access
  guarantees: The [spectral oracle model](/explore/library/declarations/NLAlib.Ops.RealKernels.denseSpectralOracle/) supplies exact scalar operations, vector kernels and comparisons. The solver can read $\mathbf{A}$ only by submitting a block.
---

::: implementation
schema: implementation/v1
id: batched-fixed-execution
label: Main theorem
title: Fixed-horizon CG with a matrix oracle
procedure:
  input:
  - name: $\mathbf{A}$
    type: Hidden real $n\times n$ matrix
  - name: $\mathbf{b}$
    type: Input vector in $\mathbb{R}^n$
  - name: $\mathbf{x}_0$
    type: Initial iterate in the solution buffer, omitted by the zero-start routine
  - name: $k$
    type: Number of rounds
  output:
  - name: $\mathbf{x},\mathbf{r},\mathbf{p}$
    type: Solution iterate, residual and search direction in $\mathbb{R}^n$
  algorithm: |-
    Compute $\mathbf{r}_0=\mathbf{b}-\mathbf{A}\mathbf{x}_0$. The zero-start entry point fills $\mathbf{x}_0$ with zeros and uses the same initializer.

    Start with $\mathbf{p}=\mathbf{r}_0$. Query $\mathbf{A}\mathbf{p}$ once per round. Recompute the residual inner products for the step length and direction update.
  algorithm_sources:
  - decl:NLAlib.Krylov.Oracle.fixedCG
  - decl:NLAlib.Krylov.CG.HSCG.solveRoutine
  - decl:NLAlib.Krylov.CG.HSCG.solve
  - decl:NLAlib.Krylov.CG.HSCG.step
  - decl:NLAlib.Ops.SingletonOracle.table
  - decl:NLAlib.Ops.BatchedOperatorOp.matvec
  - decl:NLAlib.Ops.SingletonOracle.column
  - decl:NLAlib.Krylov.Oracle.fixedCGZero
  - decl:NLAlib.Krylov.CG.HSCG.zeroStartRoutine
models:
  exact:
    contract:
      model_note: The [spectral oracle model](/explore/library/declarations/NLAlib.Ops.RealKernels.denseSpectralOracle/)
        supplies exact scalar operations, vector kernels and comparisons. The solver can read $\mathbf{A}$ only by submitting
        a block.
      model_definition: |-
        One forward batch of width $w$ costs one pass and $w$ products. A vector occupies a block of width one. Every recurrence uses local scalar and BLAS operations. No spectral operation is called.

        For local arithmetic, charge $2n$ for a dot product or an axpy, $n$ for reciprocal scaling and one for negation, division or square root. Exclude copies, tests, constants and work inside oracle calls. The formulas price the static operation counts.
    work:
      cost: Initialization costs $2n$. Each round adds three dots, three axpy updates, two divisions and one negation.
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
        count: $2n+k(12n+3)$
        guarantee: Initialization costs $2n$. Each round adds three dots, three axpy updates, two divisions and one negation.
    space:
      storage:
      - name: Output entries
        count: $3n$
        details: Caller-owned real entries.
      - name: Peak scratch entries
        count: $2n+4$
        details: Upper bound for explicit temporary storage.
      memory_notes: The caller supplies separate state buffers. The scratch bound excludes primitive workspace and the
        returned arrays. The block adapter uses the existing vector buffers.
    evidence:
      cost_sources:
      - decl:NLAlib.Ops.BatchedOperatorOp.matvec_oracleCost
      - decl:NLAlib.Krylov.Oracle.fixedCG_oracleCost
      - decl:NLAlib.Krylov.CG.HSCG.solveCount
      - decl:NLAlib.Krylov.CG.HSCG.solvePeak
      - decl:NLAlib.Ops.SingletonOracle.count_le
      - decl:NLAlib.Ops.SingletonOracle.peak_le
      - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
      - decl:NLAlib.Krylov.Oracle.fixedCGZero_oracleCost
      - decl:NLAlib.Ops.exec_within
    result:
      assumptions: Assume $\mathbf{A}$ is symmetric positive definite and all operations are exact. Require $k$ at most
        the Krylov grade of $\mathbf{A}$ at $\mathbf{r}_0$.
      accuracy: The output is the exact CG state after $k$ rounds.
      sources:
      - decl:NLAlib.Ops.BatchedOperatorOp.matvec_meets
      - decl:NLAlib.Krylov.Oracle.fixedCG_meets
      - decl:NLAlib.Krylov.CG.HSCG.solveSpec
      - decl:NLAlib.Krylov.Oracle.local_of_contracts
      - decl:NLAlib.Ops.SingletonOracle.matvec
      - decl:NLAlib.Krylov.Oracle.fixedCGZero_meets
::: end-implementation

{{ generated:implementation-source }}
