---
uid: 5f5fb36d-95fb-511d-aa13-6094fec28f68
kind: implementation
id: batched
algorithm: golub-kahan
title: Block Golub–Kahan with a matrix oracle
summary: Submit a whole block at once in each direction.
status: ready
order: 5
requires_certificate: NLAlib.Krylov.GolubKahan.Band.Oracle.solve_oracleCost
implementation_declarations:
- NLAlib.Krylov.GolubKahan.Band.Oracle.solve
- NLAlib.Krylov.GolubKahan.Band.routineWith
- NLAlib.Krylov.GolubKahan.Band.solveWith
- NLAlib.Krylov.GolubKahan.Band.stepWith
- NLAlib.Krylov.GolubKahan.Band.Oracle.batch
arithmetic_models:
- id: exact
  analyses: [golub-kahan/exact]
  custom_model: true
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
    Extend the empty basis with $\mathbf{\Omega}$ to obtain the first right block $\mathbf{V}_0$. For $j=0,\ldots,q-1$, query $\mathbf{A}\mathbf{V}_j$ and extend the left basis to obtain $\mathbf{U}_j$. Then query $\mathbf{A}^\top\mathbf{U}_j$ and extend the right basis to obtain $\mathbf{V}_{j+1}$.

    The adjoint input depends on the first answer. Each round therefore needs two passes. The [column driver](/explore/algorithms/golub-kahan/implementations/full-reorthogonalization/) applies each direction one vector at a time.
  algorithm_sources:
  - decl:NLAlib.Krylov.GolubKahan.Band.Oracle.solve
  - decl:NLAlib.Krylov.GolubKahan.Band.routineWith
  - decl:NLAlib.Krylov.GolubKahan.Band.solveWith
  - decl:NLAlib.Krylov.GolubKahan.Band.stepWith
  - decl:NLAlib.Krylov.GolubKahan.Band.Oracle.batch
models:
  exact:
    contract:
      model_note: The oracle accepts forward and adjoint blocks. Tape draws and basis extensions only access local data.
      model_definition: One submitted batch counts as a pass even at width zero. Each column counts as one product in
        its direction. Let $E(d,s,b)$ price an exact extension of a basis with $s$ stored columns by $b$ columns of length
        $d$.
    work:
      cost: |-
        The driver performs $1+2q$ extensions. Their local arithmetic cost is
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
      - name: Local arithmetic
        count: $F$
        guarantee: The $1+2q$ basis extensions are priced by the sum above.
    space:
      storage:
      - name: Output entries
        count: $mqb+n(q+1)b+b^2(q+1)^2$
        details: Both bases and all three coefficient arrays.
      - name: Peak scratch entries
        count: $b\max(m,n)$
        details: One reusable product block.
      memory_notes: The driver reuses one $\max(m,n)\times b$ scratch block. The coefficient arrays use $b^2$, $b^2q(q+1)/2$
        and $b^2q(q+3)/2$ entries. Primitive workspace is separate.
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.GolubKahan.Band.Oracle.solve_oracleCost
      - decl:NLAlib.Krylov.GolubKahan.Band.coefOffsetR
      - decl:NLAlib.Krylov.GolubKahan.Band.coefOffsetS
      - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
      - decl:NLAlib.Ops.exec_within
    result:
      assumptions: Assume exact forward and adjoint products for the same matrix, exact basis extensions and exact tape
        draws. The starting block can be rank deficient.
      accuracy: The five output blocks decode to a full block Golub–Kahan run on the actual starting sample. The tape
        advances by exactly $nb$ words.
      sources:
      - decl:NLAlib.Krylov.GolubKahan.Band.Oracle.solve_meets
      - decl:NLAlib.Krylov.GolubKahan.Band.routineWith_meets
      - decl:NLAlib.Krylov.GolubKahan.Band.solveSpec
      - decl:NLAlib.Krylov.GolubKahan.Band.AppliesBlock
::: end-implementation

{{ generated:implementation-source }}
