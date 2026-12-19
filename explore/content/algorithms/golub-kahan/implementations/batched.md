---
uid: 5f5fb36d-95fb-511d-aa13-6094fec28f68
kind: implementation
id: batched
algorithm: golub-kahan
title: Block Golub–Kahan with a matrix oracle
summary: Submit a whole block at once in each direction.
status: ready
order: 5
requires_certificate: NLAlib.Krylov.GolubKahan.Band.Oracle.CGS2.routine_oracleCost
implementation_declarations:
- NLAlib.Krylov.GolubKahan.Band.Oracle.CGS2.routine
- NLAlib.Krylov.GolubKahan.Band.routineWith
- NLAlib.Krylov.GolubKahan.Band.solveWith
- NLAlib.Krylov.GolubKahan.Band.stepWith
- NLAlib.Krylov.GolubKahan.Band.Oracle.batch
arithmetic_models:
- id: exact
  analysis_bindings:
    golub-kahan/exact:
      source: decl:NLAlib.Krylov.GolubKahan.Band.Oracle.CGS2.routine_meets
      application: >-
        Use the exact block run with the starting block read from the tape. Check rank hypotheses separately.
  analyses: [golub-kahan/exact]
  title: Exact real arithmetic with batched matrix access
  guarantees: The oracle accepts forward and adjoint blocks. Tape draws and basis extensions only access local data.
---

::: implementation
schema: implementation/v1
id: batched-execution
label: Main theorem
title: Block Golub–Kahan with a matrix oracle
procedure:
  input:
  - name: $\mathbf{A}$
    type: Hidden real $m\times n$ matrix
  - name: $b,q$
    type: Block width and number of rounds
  - name: $\mathbf{\Omega}$
    type: Starting block drawn from $nb$ tape entries
  output:
  - name: $\mathbf{U},\mathbf{V}$
    type: Left and right bases with $qb$ and $(q+1)b$ column slots
  - name: $\mathbf{G},\mathbf{R},\mathbf{S}$
    type: Start coefficients and two packed coefficient arrays
  algorithm: |-
    Each extension uses two passes of classical Gram–Schmidt. The threshold is zero. A column with zero residual norm leaves a zero column in its slot.

    Extend the empty basis with $\mathbf{\Omega}$ to obtain the first right block $\mathbf{V}_0$. For $j=0,\ldots,q-1$, query $\mathbf{A}\mathbf{V}_j$ and extend the left basis to obtain $\mathbf{U}_j$. Then query $\mathbf{A}^{\mathsf{T}}\mathbf{U}_j$ and extend the right basis to obtain $\mathbf{V}_{j+1}$.

    The adjoint input depends on the first answer. Each round therefore needs two passes. The [column driver](/explore/algorithms/golub-kahan/implementations/full-reorthogonalization/) applies each direction one vector at a time.
  algorithm_sources:
  - decl:NLAlib.Krylov.GolubKahan.Band.Oracle.CGS2.routine
  - decl:NLAlib.CGS2.cgs2ExtendRoutine
  - decl:NLAlib.Krylov.GolubKahan.Band.Oracle.CGS2.table
  - decl:NLAlib.Krylov.GolubKahan.Band.routineWith
  - decl:NLAlib.Krylov.GolubKahan.Band.solveWith
  - decl:NLAlib.Krylov.GolubKahan.Band.stepWith
  - decl:NLAlib.Krylov.GolubKahan.Band.Oracle.batch
models:
  exact:
    contract:
      model_note: The oracle accepts forward and adjoint blocks. Tape draws and basis extensions only access local data.
      certified_model:
        profile: blas-batched-sampled
        algorithm: NLAlib.Krylov.GolubKahan.Band.Oracle.CGS2.algorithm
      operation_guarantees: One submitted batch counts as a pass even at width zero. Each column counts as one product
        in its direction. Let $E(d,s,b)$ price an exact extension of a basis with $s$ stored columns by $b$ columns of
        length $d$.
    work:
      cost: |-
        For column $i=0,\ldots,b-1$ put $h=s+i$. Two passes against $h$ columns use $2h$ dots, negations and vector updates, plus $h$ coefficient additions. Charge $2d$ per dot or update, $2d+1$ per norm, $d$ per scaling and one per scalar arithmetic operation. Copies, constants and comparisons are excluded. Two norms, a threshold multiplication and at most one scaling give
        $$
        E(d,s,b)=\sum_{i=0}^{b-1}\left[(8d+3)(s+i)+5d+3\right].
        $$
        The driver performs $1+2q$ extensions. Their local arithmetic is bounded by
        $$
        F=E(n,0,b)+\sum_{j=0}^{q-1}\left[E(m,jb,b)+E(n,(j+1)b,b)\right].
        $$
      operations:
      - name: Passes
        count: $2q$
        guarantee: One forward and one adjoint batch per round.
      - name: Forward products
        count: $qb$
        guarantee: One product per right block column.
      - name: Adjoint products
        count: $qb$
        guarantee: One product per new left block column.
      - name: Tape reads
        count: $nb$
        guarantee: Only the initial right block uses the tape.
      - name: Local arithmetic
        count: $F$
        guarantee: The sum bounds arithmetic in all $1+2q$ extensions.
    space:
      storage:
      - name: Output entries
        count: $mqb+n(q+1)b+b^2(q+1)^2$
        details: Both bases and all three coefficient arrays.
      - name: Peak scratch entries
        count: $\le b\max(m,n)+(q+1)b+4$
        details: Product block, extension coefficients and four scalar cells.
      memory_notes: The driver reuses one $\max(m,n)\times b$ scratch block. The coefficient arrays use $b^2$, $b^2q(q+1)/2$
        and $b^2q(q+3)/2$ entries. Primitive workspace is separate. The two passes reuse the same scratch.
    evidence:
      cost_sources:
      - decl:NLAlib.CGS2.stmtCost_cgs2Extend
      - decl:NLAlib.CGS2.stmtPeak_cgs2Extend_le
      - decl:NLAlib.CGS2.cgs2ExtendColumnCount
      - decl:NLAlib.Krylov.GolubKahan.Band.Oracle.CGS2.routine_oracleCost
      - decl:NLAlib.Krylov.GolubKahan.Band.coefOffsetR
      - decl:NLAlib.Krylov.GolubKahan.Band.coefOffsetS
      - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
      - decl:NLAlib.Ops.exec_within
    result:
      assumptions: Assume exact forward and adjoint products for the same matrix, exact scalar and vector arithmetic
        and exact tape draws. The starting block can be rank deficient.
      accuracy: The five output blocks decode to a full block Golub–Kahan run on the actual starting sample. The tape
        advances by exactly $nb$ words.
      finite_execution:
        source: decl:NLAlib.Krylov.GolubKahan.Band.Oracle.CGS2.run_checked
        statement: The checked program terminates with the stated output under its model contracts. For a finite backend,
          size admission, legal initial words, the primitive contracts and sufficient payload and instruction limits
          give the same guarantee. The program budget includes control and workspace at the supplied prices.
      sources:
      - decl:NLAlib.CGS2.cgs2ExtendRoutine_meets_exact
      - decl:NLAlib.Krylov.GolubKahan.Band.Oracle.CGS2.routine_meets
      - decl:NLAlib.Krylov.GolubKahan.Band.routineWith_meets
      - decl:NLAlib.Krylov.GolubKahan.Band.solveSpec
      - decl:NLAlib.Krylov.GolubKahan.Band.AppliesBlock
::: end-implementation

{{ generated:implementation-source }}
