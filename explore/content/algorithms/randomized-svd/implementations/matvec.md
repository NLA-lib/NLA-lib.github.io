---
uid: f8b1099e-dc22-4e80-9cbc-d8031fed9a24
kind: implementation
id: matvec
algorithm: randomized-svd
title: Randomized SVD by individual products
summary: Use each forward answer as an adjoint probe and return both sketch buffers.
status: ready
order: 10
requires_certificate: NLAlib.LowRank.eval_rsvdRoutine
implementation_declarations:
- NLAlib.LowRank.rsvdRoutine
arithmetic_models:
- id: exact
  title: Exact real matrix-vector products
  custom_model: true
  guarantees: >-
    Each call writes one exact forward or transpose product to its destination column.
---

::: implementation-theorem
id: sketch-transcript
label: Main theorem
title: The adjoint loop reads the forward answers
input:
- name: $A$
  type: Hidden real $m\times n$ matrix
- name: $X$
  type: Starting block in $\mathbb R^{n\times\ell}$
output:
- name: $Y$
  type: Forward block in $\mathbb R^{m\times\ell}$
- name: $Z$
  type: Adjoint block in $\mathbb R^{n\times\ell}$
algorithm: |-
  1. For each column $x_j$ of $X$, store $y_j=Ax_j$ in $Y$.
  2. Read the completed $Y$ one column at a time and store $A^\top y_j$ in column $j$ of $Z$.
algorithm_sources:
- decl:NLAlib.LowRank.rsvdRoutine
- decl:NLAlib.QueryAlgorithm.rsvdQueries
models:
  exact:
    model_note: >-
      The program reads $A$ only through single-vector products. The caller supplies the starting columns and storage.
    model_definition: |-
      The [exact operator pair](/explore/library/declarations/NLAlib.Ops.IsExactMatvecPair/) maps $x\in\mathbb R^n$ to $Ax$ and $y\in\mathbb R^m$ to $A^\top y$. Each call counts once in its direction. The two operations are total on valid buffers. No sampling or factorization occurs inside the routine.
    assumptions: >-
      Use the exact operator pair. Store columns consecutively from offset zero in separate buffers, in the order $X,Y,Z$. Reserve at least $m\ell$ and $n\ell$ real entries for $Y$ and $Z$, respectively.
    accuracy: >-
      Execution succeeds and writes $Y=AX$ and $Z=A^\top Y$. These buffers agree with the two response blocks of the randomized SVD query algorithm.
    sources:
    - decl:NLAlib.LowRank.eval_rsvdRoutine
    - decl:NLAlib.LowRank.eval_rsvdRoutine_blocks
    cost: >-
      Counts cover both loops. They measure calls to the operator pair. The routine has no batch or pass primitive.
    operations:
    - name: Forward products
      count: $\ell$
      guarantee: One call for each forward output column.
    - name: Adjoint products
      count: $\ell$
      guarantee: One call for each transpose output column.
    memory_notes: >-
      The caller supplies buffers with a combined minimum capacity of $n\ell+m\ell+n\ell$ real entries. This counts each buffer once and excludes workspace internal to the operator calls.
    cost_sources:
    - decl:NLAlib.LowRank.rsvdRoutine_calls
::: end-implementation-theorem

{{ generated:implementation-source }}

## From sketches to an approximation

For $m,\ell>0$, the first adjoint probe can distinguish different response histories. This [dependence on the first block](/explore/library/declarations/NLAlib.QueryAlgorithm.not_isNonAdaptive_rsvdQueries/) is a property of the query schedule. The [two-stage bound](/explore/library/declarations/NLAlib.QueryAlgorithm.isPassStructured_sketchedLowRank/) allows all columns within a stage to be submitted together.

The [query reconstruction theorem](/explore/library/declarations/NLAlib.QueryAlgorithm.run_rsvdQueries/) identifies $Y(Y^\top Y)^\dagger Z^\top$ with the range projection even when $Y$ loses rank. The [two-pass implementation](/explore/algorithms/randomized-svd/implementations/ordinary/) computes that dense output.
