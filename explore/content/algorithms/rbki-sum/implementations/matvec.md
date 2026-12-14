---
uid: 58149211-4121-47d5-bccf-9845bb450cd5
kind: implementation
id: matvec
algorithm: rbki-sum
title: Two-space Krylov by individual products
summary: Store the forward and adjoint answers for two successive Krylov runs.
status: ready
order: 10
requires_certificate: NLAlib.QueryAlgorithm.eval_rbkiSumRoutine_transcript
implementation_declarations:
- NLAlib.LowRank.rbkiSumRoutine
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
title: Both runs store the complete query transcript
input:
- name: $A$
  type: Hidden real $m\times n$ matrix
- name: $X$
  type: Starting block in $\mathbb R^{n\times\ell}$
- name: $Z$
  type: Second starting block in $\mathbb R^{n\times p}$
- name: $q,r$
  type: Nonnegative integer block counts for the first and second runs
output:
- name: $X,Z$
  type: Updated buffers containing the starts and all subsequent Gram powers
- name: $Y,W$
  type: Forward answers with $m$ rows and $q\ell$ and $rp$ columns, respectively
algorithm: |-
  1. For $j=0,\ldots,q\ell-1$, write $y_j=Ax_j$ and then $x_{j+\ell}=A^\top y_j$.
  2. For $j=0,\ldots,rp-1$, write $w_j=Az_j$ and then $z_{j+p}=A^\top w_j$.
  3. Return all four buffers. A run of depth zero keeps its start and produces no answers.
algorithm_sources:
- decl:NLAlib.LowRank.rbkiSumRoutine
- decl:NLAlib.QueryAlgorithm.rbkiSumQueries
models:
  exact:
    model_note: >-
      The program reads $A$ only through single-vector products. The caller supplies the starting columns and storage.
    model_definition: |-
      The [exact operator pair](/explore/library/declarations/NLAlib.Ops.IsExactMatvecPair/) maps $x\in\mathbb R^n$ to $Ax$ and $y\in\mathbb R^m$ to $A^\top y$. Each call counts once in its direction. The two operations are total on valid buffers. No sampling or factorization occurs inside the routine.
    assumptions: >-
      Use the exact operator pair. Store columns consecutively from offset zero in separate buffers, in the order $X,Z,Y,W$. Their capacities in real entries must be at least $n(q+1)\ell$, $n(r+1)p$, $mq\ell$ and $mrp$, respectively. The starts occupy the first $\ell$ and $p$ columns of $X$ and $Z$.
    accuracy: >-
      Execution succeeds. For each start $D$ of depth $s$, the updated buffer contains $(A^\top A)^i D$ for $0\le i\le s$ in order. Its forward buffer contains $A(A^\top A)^iD$ for $0\le i<s$. Together these give every active answer of the two-space query algorithm.
    sources:
    - decl:NLAlib.QueryAlgorithm.eval_rbkiSumRoutine_transcript
    - decl:NLAlib.LowRank.eval_rbkiSumRoutine
    cost: >-
      Counts cover both loops. They measure calls to the operator pair. The routine has no batch or pass primitive.
    operations:
    - name: Forward products
      count: $q\ell+rp$
      guarantee: One call for each forward output column.
    - name: Adjoint products
      count: $q\ell+rp$
      guarantee: One call for each transpose output column.
    memory_notes: >-
      The caller supplies buffers with a combined minimum capacity of $n((q+1)\ell+(r+1)p)+m(q\ell+rp)$ real entries. This counts each buffer once and excludes workspace internal to the operator calls.
    cost_sources:
    - decl:NLAlib.LowRank.rbkiSumRoutine_calls
::: end-implementation-theorem

{{ generated:implementation-source }}

## From sketches to an approximation

Concatenate the forward blocks as $F=[Y,W]$. Dropping the two starts from the updated buffers gives $T=A^\top F$ in matching column order. The [query algorithm](/explore/library/declarations/NLAlib.QueryAlgorithm.run_rbkiSumQueries/) reconstructs $F(F^\top F)^\dagger T^\top$, the projection onto the sum of the two spaces.

For $q\ge r$, the [batched projection](/explore/algorithms/rbki-sum/implementations/batched/) uses $r$ shared levels and $d=q-r$ additional levels. The [rank-truncated implementation](/explore/algorithms/rbki-sum/implementations/truncated-batched/) adds a local SVD.

The [Gaussian Frobenius bound](/explore/library/declarations/NLAlib.QueryAlgorithm.integral_frobNorm_sub_truncatedSVD_run_rbkiSumQueries_sq_le_of_hasLaw_gaussianMatrix/) concerns rank truncation of the reconstructed query output. The theorem above covers the four buffers returned before reconstruction.
