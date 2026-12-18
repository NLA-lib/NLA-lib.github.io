---
uid: 75f73321-da51-5434-a7a5-62f207dde11e
kind: implementation
id: full-reorthogonalization
algorithm: conjugate-gradient
title: CG with full reorthogonalization
summary: Project residuals against stored history.
status: ready
order: 2
renderer: cg
source_variant: reorth
arithmetic_models:
- id: exact
  arithmetic: exact
  program: blas-matvec
---

::: implementation
schema: implementation/v1
id: reorth-cg-output
label: Main theorem
title: CG with full residual reorthogonalization
contract:
  model_note: The recurrence uses [exact Level 1 BLAS](/explore/operation-models/level-one-blas/#exact-blas) together
    with [an exact matrix–vector oracle](/explore/operation-models/matrix-vector-oracle/#exact-matvec-oracle). Vector
    work and operator applications are counted separately.
procedure:
  input:
  - name: $\mathbf A$
    type: Real symmetric positive-definite matrix–vector oracle
  - name: $\mathbf b,\mathbf x_0$
    type: Right-hand side and starting guess in $\mathbb R^n$
  - name: $k$
    type: Nonnegative cap
  output:
  - name: $\widehat{\mathbf x}$
    type: Stored iterate of length $n$
  - name: $\widehat{\mathbf r}$
    type: Stored recurrence residual of length $n$
  - name: $\widehat{\mathbf p}$
    type: Stored search direction of length $n$
  algorithm: |-
    1. Initialize $\mathbf r=\mathbf b-\mathbf A\mathbf x_0$, $\mathbf p=\mathbf r$, and a retained residual self-product.
    2. Allocate capacity for $k$ saved residuals.
    3. While the retained residual self-product is positive, for at most $k$ rounds:
       1. Copy the current residual into its history slot.
       2. Compute the ordinary CG iterate and raw residual update.
       3. For each saved residual, compute its projection coefficient and subtract that projection from the updated residual.
       4. Form the next search direction from the reorthogonalized residual and the previous direction.
       5. Refresh the residual self-product used by the next stopping test.
    4. Release the history and return the stored state.
  algorithm_sources:
  - decl:NLAlib.Krylov.CG.Reorth.solve
  - decl:NLAlib.Krylov.CG.Reorth.round
work:
  cost: The static budget includes initialization and a triangular number of history projections, even when execution
    stops early.
  operations:
  - name: Matrix–vector oracle
    primitive: matvec
    contract: true
    oracle: matvec calls
    count: $\leq k+1$
    guarantee: Returns the exact product.
  - name: History projection
    count: $\leq k(k+1)/2$
    unit: projections
    guarantee: Each projection uses two exact dot products, one division, one negation and one scaled vector addition.
  - name: Other vector and scalar operations
    count: $O(k+1)$
    unit: primitive calls
    guarantee: Ordinary CG updates, saved-residual copies, guard-norm refreshes and exact positivity tests. With linear-cost
      vector primitives and matvec work $T(n)$, total work is $O((k+1)T(n)+n(k+1)^2)$.
  other_work:
    count: $O((n+1)(k+1)^2)$ other work
    guarantee: Charge linear work for length-$n$ vector operations and unit work for scalar and structural instructions.
      Each history projection uses two dot products and a scaled vector addition.
space:
  storage:
  - name: Abstract cell
    count: $4n+S$
    details: The right-hand side and three state vectors occupy $4n$ cells. Scoped scratch includes the $kn$ residual
      history, guard scalar, reused round buffers, and primitive/query workspace. The operator accounts separately for
      its backing storage.
    parts:
    - name: Supplied storage
      count: $4n$
    - name: Scratch
      count: $S=\operatorname{staticPeak}(R,P)$
result:
  assumptions: Assume exact scalar arithmetic, vector operations and matrix–vector products, exact decoded comparisons,
    and live separated operands with sufficient capacity.
  accuracy: Let $g=\dim\mathcal K(\mathbf A,\mathbf b-\mathbf A\mathbf x_0)$ and $m=\min(k,g)$. The run succeeds and
    its stored state is the exact CG state at step $m$, including $$\widehat{\mathbf x}=\mathsf{cg}(\mathbf A,\mathbf
    b,\mathbf x_0,m).$$ Exact convergence is a successful early exit.
  sources:
  - decl:NLAlib.Krylov.CG.Reorth.runs_solve
  - decl:NLAlib.Krylov.CG.Reorth.staticCost_solve
  - decl:NLAlib.Krylov.CG.Reorth.staticPeak_solve_le
::: end-implementation

## Mathematical method

{{ generated:mathematical-method }}

## Algorithm


Project residuals against stored history.

{{ generated:cg-definition }}

## Model of arithmetic

{{ generated:arithmetic-model-selector }}

## Operations and Storage

{{ generated:cg-resources }}

## Accuracy

{{ generated:cg-accuracy-exact }}

## Not yet presented

{{ generated:cg-coverage }}
