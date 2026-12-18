---
uid: 1e317377-7539-562d-8117-630380798dd9
kind: implementation
id: batched
algorithm: preconditioned-conjugate-gradient
title: PCG with two matrix oracles
summary: Count system products and inverse preconditioner applications independently.
status: ready
order: 6
requires_certificate: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
implementation_declarations:
- NLAlib.Krylov.Oracle.PCG.solve
- NLAlib.Krylov.CG.HSPCG.solveRoutine
- NLAlib.Krylov.CG.HSPCG.solve
- NLAlib.Krylov.CG.HSPCG.step
- NLAlib.Krylov.Oracle.PCG.linkTable
- NLAlib.Ops.IndexedOracle.matvec
- NLAlib.Ops.BatchedOperatorOp.matvec
- NLAlib.Ops.SingletonOracle.column
- NLAlib.Krylov.Oracle.PCG.zero
- NLAlib.Krylov.CG.HSPCG.zeroStartRoutine
arithmetic_models:
- id: exact
  custom_model: true
  title: Exact real arithmetic with batched matrix access
  guarantees: Two distinct forward oracles supply $\mathbf{A}$ and $\mathbf{P}$. The latter already represents the applied inverse. Local arithmetic and BLAS operations are exact.
---

::: implementation
schema: implementation/v1
id: batched-execution
label: Main theorem
title: PCG with two matrix oracles
procedure:
  input:
  - name: $\mathbf{A}$
    type: Hidden real $n\times n$ matrix
  - name: $\mathbf{P}$
    type: Hidden applied inverse preconditioner of size $n\times n$
  - name: $\mathbf{b}$
    type: Input vector in $\mathbb{R}^n$
  - name: $\mathbf{x}_0$
    type: Initial iterate in the solution buffer, omitted by the zero-start routine
  - name: $k$
    type: Number of rounds
  output:
  - name: $\mathbf{x},\mathbf{r},\mathbf{p}$
    type: Solution iterate, residual and search direction in $\mathbb{R}^n$
  - name: $\mathbf{z}$
    type: Preconditioned residual $\mathbf{P}\mathbf{r}$
  algorithm: |-
    Compute $\mathbf{r}_0=\mathbf{b}-\mathbf{A}\mathbf{x}_0$. The zero-start entry point fills $\mathbf{x}_0$ with zeros and uses the same initializer.

    Query $\mathbf{P}\mathbf{r}_0$ to initialize the search direction. Each round queries $\mathbf{A}\mathbf{p}$, updates the iterate and residual, then applies $\mathbf{P}$ to the new residual. Those two requests are dependent.
  algorithm_sources:
  - decl:NLAlib.Krylov.Oracle.PCG.solve
  - decl:NLAlib.Krylov.CG.HSPCG.solveRoutine
  - decl:NLAlib.Krylov.CG.HSPCG.solve
  - decl:NLAlib.Krylov.CG.HSPCG.step
  - decl:NLAlib.Krylov.Oracle.PCG.linkTable
  - decl:NLAlib.Ops.IndexedOracle.matvec
  - decl:NLAlib.Ops.BatchedOperatorOp.matvec
  - decl:NLAlib.Ops.SingletonOracle.column
  - decl:NLAlib.Krylov.Oracle.PCG.zero
  - decl:NLAlib.Krylov.CG.HSPCG.zeroStartRoutine
models:
  exact:
    contract:
      model_note: Two distinct forward oracles supply $\mathbf{A}$ and $\mathbf{P}$. The latter already represents the
        applied inverse. Local arithmetic and BLAS operations are exact.
      model_definition: |-
        The cost theorem selects the system with `prec = false` and the inverse preconditioner with `prec = true`. One forward batch of width $w$ costs one pass and $w$ products. A vector occupies a block of width one. Every recurrence uses local scalar and BLAS operations. No spectral operation is called.

        For local arithmetic, charge $2n$ for a dot product or an axpy, $n$ for reciprocal scaling and one for negation, division or square root. Exclude copies, tests, constants and work inside oracle calls. The formulas price the static operation counts.
    work:
      cost: Initialization uses one axpy. Each round uses three dots, three axpy updates, two divisions and one negation.
      operations:
      - name: Passes over the system matrix
        count: $k+1$
        guarantee: One for initialization and one per executed round.
      - name: Forward products
        count: $k+1$
        guarantee: Each request to $\mathbf{A}$ has width one.
      - name: Preconditioner passes
        count: $k+1$
        guarantee: One forward product with $\mathbf{P}$ per pass, counted separately.
      - name: Adjoint products
        count: $0$
        guarantee: Only forward batches are requested.
      - name: Local arithmetic
        count: $2n+k(12n+3)$
        guarantee: Initialization uses one axpy. Each round uses three dots, three axpy updates, two divisions and one
          negation.
    space:
      storage:
      - name: Output entries
        count: $4n$
        details: Caller-owned real entries.
      - name: Peak scratch entries
        count: $2n+4$
        details: Upper bound for explicit temporary storage.
      memory_notes: The caller supplies separate state buffers. The scratch bound excludes primitive workspace and the
        returned arrays. The block adapter uses the existing vector buffers.
    evidence:
      cost_sources:
      - decl:NLAlib.Ops.IndexedOracle.queries_one
      - decl:NLAlib.Ops.Count.oracle_resources
      - decl:NLAlib.Ops.BatchedOperatorOp.matvec_oracleCost
      - decl:NLAlib.Krylov.Oracle.PCG.solve_oracleCost
      - decl:NLAlib.Krylov.CG.HSPCG.solveCount
      - decl:NLAlib.Krylov.CG.HSPCG.solvePeak
      - decl:NLAlib.Krylov.Oracle.PCG.count_le
      - decl:NLAlib.Krylov.Oracle.PCG.queries
      - decl:NLAlib.Krylov.Oracle.PCG.queries_mono
      - decl:NLAlib.Krylov.Oracle.PCG.zero_oracleCost
      - decl:NLAlib.Ops.exec_within
    result:
      assumptions: Assume $\mathbf{A}$ is symmetric positive definite and all operations are exact. The applied inverse
        $\mathbf{P}$ must also be symmetric positive definite. Require $k$ at most the Krylov grade of $\mathbf{P}\mathbf{A}$
        at $\mathbf{P}\mathbf{r}_0$.
      accuracy: The output is the exact preconditioned CG state after $k$ rounds.
      sources:
      - decl:NLAlib.Ops.BatchedOperatorOp.matvec_meets
      - decl:NLAlib.Krylov.Oracle.PCG.solve_meets
      - decl:NLAlib.Krylov.CG.HSPCG.solveSpec
      - decl:NLAlib.Krylov.Oracle.PCG.system
      - decl:NLAlib.Krylov.Oracle.PCG.zero_meets
::: end-implementation

{{ generated:implementation-source }}
