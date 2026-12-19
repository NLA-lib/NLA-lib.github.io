---
uid: 8022b33f-300a-5c7b-8ed8-af94fa11a561
kind: implementation
id: standard
algorithm: preconditioned-conjugate-gradient
title: Standard PCG recurrence
summary: Apply a supplied inverse preconditioner in the CG recurrence.
status: ready
order: 1
sections_collapsed: true
arithmetic_models:
- id: exact
  analysis_bindings:
    preconditioned-conjugate-gradient/exact:
      source: decl:NLAlib.Krylov.CG.HSPCG.runs_solve
      application: >-
        Use the exact PCG iterate at horizon $k$ with the supplied inverse preconditioner $\mathbf{C}$
        and the same starting guess.
  analyses: [preconditioned-conjugate-gradient/exact]
  arithmetic: exact
library_algorithm: pcg
search_aliases:
- preconditioned CG
---

Apply the supplied inverse preconditioner to the residual before updating the search direction.

::: implementation
schema: implementation/v1
id: pcg-output
label: Main theorem
title: Exact preconditioned CG
contract:
  model_note:
    if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: "The recurrence uses [exact Level 1 BLAS](/explore/operation-models/level-one-blas/#exact-blas) and two\
      \ independent instances of [an exact matrix–vector oracle](/explore/operation-models/matrix-vector-oracle/#exact-matvec-oracle),\
      \ one for the matrix and one for the preconditioner.\n\nThe system and inverse preconditioner have separate oracles.\
      \ Each pass submits a single vector. The zero-start entry point writes zeros before the same initialization, so\
      \ it also queries the initial product. "
    absent: The recurrence uses [exact Level 1 BLAS](/explore/operation-models/level-one-blas/#exact-blas) and two independent
      instances of [an exact matrix–vector oracle](/explore/operation-models/matrix-vector-oracle/#exact-matvec-oracle),
      one for the matrix and one for the preconditioner.
procedure:
  input:
  - name: $\mathbf A,\mathbf C$
    type: Real symmetric positive-definite system and inverse-preconditioner oracles
  - name: $\mathbf b,\mathbf x_0$
    type: Right-hand side and starting guess in $\mathbb R^n$
  - name: $k$
    type: Nonnegative iteration horizon
  output:
  - name: $\widehat{\mathbf x}$
    type: Stored iterate of length $n$
  - name: $\widehat{\mathbf r}$
    type: Stored recurrence residual of length $n$
  - name: $\widehat{\mathbf z}$
    type: Stored preconditioned residual of length $n$
  - name: $\widehat{\mathbf p}$
    type: Stored search direction of length $n$
  algorithm: |-
    1. $\mathbf r\gets\operatorname{copy}(\mathbf b)$.
    2. $\mathbf q\gets\operatorname{matvec}(\mathbf A,\mathbf x_0)$.
    3. $\mathbf r\gets\operatorname{axpy}(-1,\mathbf q,\mathbf r)$.
    4. $\mathbf z\gets\operatorname{matvec}(\mathbf C,\mathbf r)$.
    5. $\mathbf p\gets\operatorname{copy}(\mathbf z)$.
    6. For $j=1,\ldots,k$:
       1. $\rho\gets\operatorname{dot}(\mathbf r,\mathbf z)$.
       2. $\mathbf q\gets\operatorname{matvec}(\mathbf A,\mathbf p)$.
       3. $s\gets\operatorname{dot}(\mathbf p,\mathbf q)$.
       4. $\alpha\gets\rho/s$.
       5. $\mathbf x\gets\operatorname{axpy}(\alpha,\mathbf p,\mathbf x)$.
       6. $t\gets-\alpha$.
       7. $\mathbf r\gets\operatorname{axpy}(t,\mathbf q,\mathbf r)$.
       8. $\mathbf z\gets\operatorname{matvec}(\mathbf C,\mathbf r)$.
       9. $s\gets\operatorname{dot}(\mathbf r,\mathbf z)$.
       10. $\beta\gets s/\rho$.
       11. $\mathbf v\gets\operatorname{copy}(\mathbf z)$.
       12. $\mathbf v\gets\operatorname{axpy}(\beta,\mathbf p,\mathbf v)$.
       13. $\mathbf p\gets\operatorname{copy}(\mathbf v)$.
  algorithm_sources:
  - decl:NLAlib.Krylov.CG.HSPCG.solve
  - decl:NLAlib.Krylov.CG.HSPCG.step
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Krylov.Oracle.PCG.solve
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Krylov.CG.HSPCG.solveRoutine
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Krylov.Oracle.PCG.linkTable
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Ops.IndexedOracle.matvec
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Ops.BatchedOperatorOp.matvec
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Ops.SingletonOracle.column
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Krylov.Oracle.PCG.zero
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Krylov.CG.HSPCG.zeroStartRoutine
work:
  cost:
    if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: These bounds include initialization. Charge $2n$ for each dot product or axpy and one for each scalar division
      or negation. Copies, tests, constants and work inside the oracles are excluded from local arithmetic.
    absent: Counts include initialization. The full instruction manifest additionally charges structural instructions
      at the declared weights.
  resource_bounds:
    if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present:
    - name: Passes over the system matrix
      count: $k+1$
      guarantee: One system product at initialization and one per round.
    - name: Forward products
      count: $k+1$
      guarantee: Each request to $\mathbf{A}$ has width one.
    - name: Preconditioner passes
      count: $k+1$
      guarantee: One application of $\mathbf C$ at initialization and one after each system product in the loop. Each
        application is a forward product of width one.
    - name: Adjoint products
      count: $0$
      guarantee: Only forward batches are requested.
    - name: Local arithmetic
      count: $2n+k(12n+3)$
      guarantee: Initialization uses one axpy. Each round uses three dots, three axpy updates, two divisions and one
        negation.
  operations:
  - name: System matrix–vector product
    primitive: matvec
    contract: true
    oracle: system matvecs
    count: $\leq k+1$
    guarantee: Returns $\mathbf A\mathbf v$ exactly.
  - name: Inverse-preconditioner product
    primitive: inverse-preconditioner-product
    contract: true
    oracle: preconditioner calls
    count: $\leq k+1$
    guarantee: Returns $\mathbf C\mathbf v$ exactly, with its own work and workspace charge.
  - name: Vector operations
    count: $\leq 8k+3$
    call_unit: vector calls
    guarantee: One call acts on length-$n$ vectors. The bound adds the dot products, AXPYs and vector copies, including
      initialization.
    operations:
    - name: Dot product
      primitive: dot-product
      contract: true
      count: $\leq 3k$
      guarantee: Returns an exact length-$n$ inner product.
    - name: Scaled vector addition
      primitive: axpy
      contract: true
      count: $\leq 3k+1$
      guarantee: Updates the destination by the exact scaled source.
    - name: Vector copy
      primitive: vector-copy
      contract: true
      count: $\leq 2k+2$
      guarantee: Copies words exactly.
  - name: Scalar arithmetic
    count: $O(k+1)$
    unit: instructions
    guarantee: Exact scalar division, negation and the minus-one literal.
  other_work:
    count: $O(k+1)$ scalar and control instructions
    guarantee: Scalar operations, tests and control take a constant number of instructions per round and at initialization.
      At linear work per vector call, all work outside the oracles is $O((n+1)(k+1))$ work units.
space:
  peak_memory: $5n+S$ abstract cells
  storage:
  - name: Supplied storage
    count: $5n$
  - name: Scratch
    count: $S=\operatorname{staticPeak}(R,P)$
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present:
      name: Output entries
      count: $4n$
      details: Caller-owned real entries.
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present:
      name: Peak scratch entries
      count: $2n+4$
      details: Upper bound for explicit temporary storage.
  memory_notes: The five supplied vectors are the right-hand side and four state vectors. $P$ is this closed solver.
    The bound includes scoped allocation and declared primitive/query workspace. Both operators account for backing storage
    separately. The output is part of the supplied storage. Explicit scratch excludes workspace inside primitive operations.
evidence:
  cost_sources:
  - decl:NLAlib.Krylov.CG.HSPCG.staticCost_solve
  - decl:NLAlib.Krylov.CG.HSPCG.staticPeak_solve_le
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Ops.IndexedOracle.queries_one
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Ops.Count.oracle_resources
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Ops.BatchedOperatorOp.matvec_oracleCost
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Krylov.Oracle.PCG.solve_oracleCost
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Krylov.CG.HSPCG.solveCount
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Krylov.CG.HSPCG.solvePeak
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Krylov.Oracle.PCG.count_le
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Krylov.Oracle.PCG.queries
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Krylov.Oracle.PCG.queries_mono
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Krylov.Oracle.PCG.zero_oracleCost
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Ops.exec_within
result:
  assumptions: Assume exact arithmetic, exact vector operations and both exact operator actions. Supply separated live
    buffers with room for all outputs. Require $k\le\dim\mathcal K(\mathbf C\mathbf A,\mathbf C(\mathbf b-\mathbf A\mathbf
    x_0))$. This is a fixed-horizon routine, so the grade condition prevents a later division after convergence.
  accuracy: The run succeeds and stores the exact PCG state at horizon $k$, in particular $$\widehat{\mathbf x}=\mathsf{pcg}(\mathbf
    A,\mathbf C,\mathbf b,\mathbf x_0,k).$$ The inverse preconditioner is supplied, not constructed by the routine.
  sources:
  - decl:NLAlib.Krylov.CG.HSPCG.runs_solve
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Ops.BatchedOperatorOp.matvec_meets
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Krylov.Oracle.PCG.solve_meets
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Krylov.CG.HSPCG.solveSpec
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Krylov.Oracle.PCG.system
  - if_declaration: NLAlib.Krylov.Oracle.PCG.solve_oracleCost
    present: decl:NLAlib.Krylov.Oracle.PCG.zero_meets
::: end-implementation

## @analysis Rounded execution

The [stored rounded implementation from zero](/explore/algorithms/preconditioned-conjugate-gradient/implementations/stored-rounded-zero-start/)
has its own listing, instruction bound and physical prefix certificate.
`Krylov.CG.HSPCG.Rounded.solve` assumes that the supplied iterate is zero, and
`Krylov.CG.HSPCG.Rounded.zeroStart` first writes that zero iterate; the stored
scalar certificates are for the program lowered from `zeroStart`. A rounded
certificate for a general starting guess is not presented.
