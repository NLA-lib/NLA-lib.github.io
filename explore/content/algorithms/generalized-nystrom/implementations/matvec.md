---
uid: 00acc0d0-927d-46d2-b6c8-7a64eeec1500
kind: implementation
id: matvec
algorithm: generalized-nystrom
title: Generalized Nyström by individual products
summary: Compute both sketches from fixed test columns. The routine returns the two buffers.
status: ready
order: 10
requires_certificate: NLAlib.LowRank.eval_generalizedNystromRoutine
implementation_declarations:
- NLAlib.LowRank.generalizedNystromRoutine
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
title: Both buffers contain the fixed-query transcript
input:
- name: $A$
  type: Hidden real $m\times n$ matrix
- name: $X$
  type: Starting block in $\mathbb R^{n\times\ell}$
- name: $P$
  type: Left test block in $\mathbb R^{m\times p}$
output:
- name: $Y$
  type: Forward block in $\mathbb R^{m\times\ell}$
- name: $Z$
  type: Adjoint block in $\mathbb R^{n\times p}$
algorithm: |-
  1. For each column $x_j$ of $X$, write $Ax_j$ into column $j$ of $Y$.
  2. For each column $p_i$ of $P$, write $A^\top p_i$ into column $i$ of $Z$.
algorithm_sources:
- decl:NLAlib.LowRank.generalizedNystromRoutine
- decl:NLAlib.QueryAlgorithm.generalizedNystromQueries
models:
  exact:
    model_note: >-
      The program reads $A$ only through single-vector products. The caller supplies the starting columns and storage.
    model_definition: |-
      The [exact operator pair](/explore/library/declarations/NLAlib.Ops.IsExactMatvecPair/) maps $x\in\mathbb R^n$ to $Ax$ and $y\in\mathbb R^m$ to $A^\top y$. Each call counts once in its direction. The two operations are total on valid buffers. No sampling or factorization occurs inside the routine.
    assumptions: >-
      Use the exact operator pair. Store columns consecutively from offset zero in separate buffers, in the order $X,P,Y,Z$. Reserve at least $m\ell$ and $np$ real entries for $Y$ and $Z$, respectively.
    accuracy: >-
      Execution succeeds and writes $Y=AX$ and $Z=A^\top P$. These are the two response blocks of the generalized Nyström query algorithm.
    sources:
    - decl:NLAlib.LowRank.eval_generalizedNystromRoutine
    - decl:NLAlib.LowRank.eval_generalizedNystromRoutine_blocks
    cost: >-
      Counts cover both loops. They measure calls to the operator pair. The routine has no batch or pass primitive.
    operations:
    - name: Forward products
      count: $\ell$
      guarantee: One call for each forward output column.
    - name: Adjoint products
      count: $p$
      guarantee: One call for each transpose output column.
    memory_notes: >-
      The caller supplies buffers with a combined minimum capacity of $n\ell+mp+m\ell+np$ real entries. This counts each buffer once and excludes workspace internal to the operator calls.
    cost_sources:
    - decl:NLAlib.LowRank.generalizedNystromRoutine_calls
::: end-implementation-theorem

{{ generated:implementation-source }}

## From sketches to an approximation

Both inputs are fixed before the first answer arrives. The [non-adaptivity theorem](/explore/library/declarations/NLAlib.QueryAlgorithm.isNonAdaptive_generalizedNystromQueries/) explains why the two loops can share a pass. The [query reconstruction theorem](/explore/library/declarations/NLAlib.QueryAlgorithm.run_generalizedNystromQueries/) identifies $Y(P^\top Y)^\dagger Z^\top$ with generalized Nyström.

The [one-pass implementation](/explore/algorithms/generalized-nystrom/implementations/batched/) submits both blocks together and returns the dense approximation.
