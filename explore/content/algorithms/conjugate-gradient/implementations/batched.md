---
uid: 63909aa2-476e-5d99-8e8c-c974faeb8b27
kind: implementation
id: batched
algorithm: conjugate-gradient
title: Capped CG with a matrix oracle
summary: Carry the squared residual norm between rounds and stop at exact convergence.
status: ready
order: 6
requires_certificate: NLAlib.Krylov.Oracle.cg_oracleCost
implementation_declarations:
- NLAlib.Krylov.Oracle.cg
- NLAlib.Krylov.CG.HSCG.Carried.solveRoutine
- NLAlib.Krylov.CG.HSCG.Carried.solve
- NLAlib.Krylov.CG.HSCG.Carried.step
- NLAlib.Ops.SingletonOracle.table
- NLAlib.Ops.BatchedOperatorOp.matvec
- NLAlib.Ops.SingletonOracle.column
- NLAlib.Krylov.Oracle.cgZero
- NLAlib.Krylov.CG.HSCG.Carried.zeroStartRoutine
arithmetic_models:
- id: exact
  custom_model: true
  title: Exact real arithmetic with batched matrix access
  guarantees: The [spectral oracle model](/explore/library/declarations/NLAlib.Ops.RealKernels.denseSpectralOracle/) supplies exact scalar operations, vector kernels and comparisons. The solver can read $\mathbf{A}$ only by submitting a block.
---

::: implementation
schema: implementation/v1
id: batched-execution
label: Main theorem
title: Capped CG with a matrix oracle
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
  - name: $\rho$
    type: Squared residual norm $\mathbf{r}^{\top}\mathbf{r}$
  algorithm: |-
    Compute $\mathbf{r}_0=\mathbf{b}-\mathbf{A}\mathbf{x}_0$. The zero-start entry point fills $\mathbf{x}_0$ with zeros and uses the same initializer.

    Initialize $\mathbf{p}=\mathbf{r}_0$ and $\rho=\mathbf{r}_0^\top\mathbf{r}_0$. While $\rho>0$ and the cap permits, query $\mathbf{A}\mathbf{p}$, update the iterate and residual, then use the new squared norm to form the next direction.
  algorithm_sources:
  - decl:NLAlib.Krylov.Oracle.cg
  - decl:NLAlib.Krylov.CG.HSCG.Carried.solveRoutine
  - decl:NLAlib.Krylov.CG.HSCG.Carried.solve
  - decl:NLAlib.Krylov.CG.HSCG.Carried.step
  - decl:NLAlib.Ops.SingletonOracle.table
  - decl:NLAlib.Ops.BatchedOperatorOp.matvec
  - decl:NLAlib.Ops.SingletonOracle.column
  - decl:NLAlib.Krylov.Oracle.cgZero
  - decl:NLAlib.Krylov.CG.HSCG.Carried.zeroStartRoutine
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
      cost: Initialization costs $4n$. Each round adds two dot products, three axpy updates, two divisions and one negation.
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
        count: $4n+k(10n+3)$
        guarantee: Initialization costs $4n$. Each round adds two dot products, three axpy updates, two divisions and
          one negation.
    space:
      storage:
      - name: Output entries
        count: $3n+1$
        details: Caller-owned real entries.
      - name: Peak scratch entries
        count: $n+3$
        details: Upper bound for explicit temporary storage.
      memory_notes: The caller supplies separate state buffers. The scratch bound excludes primitive workspace and the
        returned arrays. The block adapter uses the existing vector buffers.
    evidence:
      cost_sources:
      - decl:NLAlib.Ops.BatchedOperatorOp.matvec_oracleCost
      - decl:NLAlib.Krylov.Oracle.cg_oracleCost
      - decl:NLAlib.Krylov.CG.HSCG.Carried.solveCount
      - decl:NLAlib.Krylov.CG.HSCG.Carried.solvePeak
      - decl:NLAlib.Ops.SingletonOracle.count_le
      - decl:NLAlib.Ops.SingletonOracle.peak_le
      - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
      - decl:NLAlib.Krylov.Oracle.cgZero_oracleCost
      - decl:NLAlib.Ops.exec_within
    result:
      assumptions: Assume $\mathbf{A}$ is symmetric positive definite and all operations are exact. Any cap is allowed,
        including zero.
      accuracy: The output is the exact CG state after $\min(k,g)$ rounds, where $g$ is the Krylov grade at the initial
        residual.
      sources:
      - decl:NLAlib.Ops.BatchedOperatorOp.matvec_meets
      - decl:NLAlib.Krylov.Oracle.cg_meets
      - decl:NLAlib.Krylov.CG.HSCG.Carried.solveSpec
      - decl:NLAlib.Krylov.Oracle.local_of_contracts
      - decl:NLAlib.Ops.SingletonOracle.matvec
      - decl:NLAlib.Krylov.Oracle.cgZero_meets
::: end-implementation

{{ generated:implementation-source }}
