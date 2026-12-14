---
uid: 8f6ec401-73fb-4f17-8f26-0100cbee4068
kind: implementation
id: batched
algorithm: rsi
title: Subspace iteration with a two-pass finish
summary: Keep the latest power block and run randomized SVD on it.
status: ready
order: 1
requires_certificate: NLAlib.LowRank.Oracle.rsi_oracleCost
implementation_declarations:
- NLAlib.LowRank.Oracle.rsi
- NLAlib.LowRank.Oracle.rsvd
- NLAlib.LowRank.batchedRSVD
- NLAlib.LowRank.Oracle.reconstruct
- NLAlib.LowRank.Oracle.pseudoinverse
- NLAlib.LowRank.Oracle.transpose
arithmetic_models:
- id: exact
  custom_model: true
  title: Exact real arithmetic with batched matrix access
  guarantees: >-
    A forward batch returns $AD$ for the submitted block $D$. An adjoint batch returns $A^\top D$. In a joint batch both inputs are fixed before either answer is available. Dense products and thin singular value decompositions are exact. Division is used only for nonzero singular values.
---

::: implementation
id: batched-queries
label:
  if_declaration: NLAlib.LowRank.Oracle.rsi_writes
  present: Main theorem
title:
  if_declaration: NLAlib.LowRank.Oracle.rsi_writes
  present: Exact execution returns the projection onto the powered sketch
input:
- name: $A$
  type: Hidden real matrix of size $m\times n$
- name: $X$
  type: Stored starting block in $\mathbb R^{n\times\ell}$
- name: $q$
  type: Number of power steps, $q\ge 0$ an integer
output:
- name: $B$
  type: Dense real $m\times n$ approximation
algorithm: |-
  1. Copy $X$ into $D$.
  2. Repeat $q$ times. Query $F=AD$, then overwrite $D$ with $A^\top F$.
  3. With $D=(A^\top A)^qX$, query $Y=AD$, set $P=Y$ and query $Z=A^\top Y$.

  Only the last pair enters the reconstruction. At $q=0$ the routine is ordinary randomized SVD.

  **Reconstruction.** Form $G=P^\top Y$ and compute its thin SVD $G=U\Sigma V^\top$. For each singular value $\sigma_j$, set $W_j=0$ if $\sigma_j=0$ and $W_j=V_j/\sigma_j$ otherwise, where subscripts denote columns. Compute

  $$
  B=\bigl(Y(WU^\top)\bigr)Z^\top.
  $$

  The identity $WU^\top=G^\dagger$ holds even when $G$ is singular.
algorithm_sources:
- decl:NLAlib.LowRank.Oracle.rsi
- decl:NLAlib.LowRank.Oracle.rsvd
- decl:NLAlib.LowRank.batchedRSVD
- decl:NLAlib.LowRank.Oracle.reconstruct
- decl:NLAlib.LowRank.Oracle.pseudoinverse
- decl:NLAlib.LowRank.Oracle.transpose
- decl:NLAlib.Ops.RealKernels.denseSpectralOracle
- decl:NLAlib.LowRank.Oracle.mul_conjTranspose_svdU_eq_pinv
- decl:NLAlib.LowRank.Oracle.reconstruction_eq_rsvd
models:
  exact:
    assumptions:
      if_declaration: NLAlib.LowRank.Oracle.rsi_writes
      present: Assume the exact spectral and batched operator contracts for the same hidden matrix. Supply the stated starting blocks in live buffers and a separate output buffer with at least $mn$ real entries. The starts are fixed for the run and may be rank deficient.
    accuracy:
      if_declaration: NLAlib.LowRank.Oracle.rsi_writes
      present: Write $\Pi_D$ for the orthogonal projector onto the column space of $D$. The run succeeds and writes $B=\Pi_{A(A^\top A)^qX} A$ at offset zero. It leaves the tape position and every cell outside the output block unchanged.
    memory_notes:
      if_declaration: NLAlib.LowRank.Oracle.rsi_writes
      present: For separate buffers, the starts require $n\ell$ real entries and the returned matrix requires $mn$. These sizes exclude other scratch and kernel workspace.
    sources:
      if_declaration: NLAlib.LowRank.Oracle.rsi_writes
      present:
        - decl:NLAlib.LowRank.Oracle.rsi_writes
        - decl:NLAlib.LowRank.Oracle.exactLocal_of_contracts
        - decl:NLAlib.Ops.RealKernels.Family.isBatchedOracle
        - decl:NLAlib.LowRank.Oracle.reconstruct_writes
        - decl:NLAlib.LowRank.Oracle.pseudoinverse_writes
    model_note: >-
      Only batched queries can read $A$. The caller supplies the starting blocks in column-major order, including any random draws. Local operations use exact real scalars, zero tests, dense products and thin SVD on stored matrices.
    model_definition: |-
      The [spectral oracle model](/explore/library/declarations/NLAlib.Ops.RealKernels.denseSpectralOracle/) extends dense spectral arithmetic with three kinds of batch. For forward width $a$ and adjoint width $b$, the charges below are ordered as (passes, forward products, adjoint products).

      - A forward batch returns $AD$ and costs $(1,a,0)$.
      - An adjoint batch returns $A^\top E$ and costs $(1,0,b)$.
      - A joint batch takes both $D$ and $E$ before returning either answer. It costs $(1,a,b)$.

      Stored matrix products, thin SVD, scalar copies, constants, multiplication, guarded division and zero tests are exact. They cost $(0,0,0)$ in these units. The model prices work and scratch separately for each kernel and its dimensions.
    cost: >-
      Each batch costs one pass, even at width zero. Each submitted column counts as one product in its direction. The bounds below cover successful executions.
    operations:
    - name: Passes
      count: $2(q+1)$
      guarantee: Each of the $q$ power steps and the final projection needs two successive batches.
    - name: Forward products
      count: $(q+1)\ell$
      guarantee: One product per column submitted to $A$.
    - name: Adjoint products
      count: $(q+1)\ell$
      guarantee: One product per column submitted to $A^\top$.
    - name: Local work
      count: No bound given
      guarantee: >-
        The SVD acts only on $G$. Dense products, copies and scalar operations contribute no queries. The query theorem gives no total arithmetic or peak storage bound.
    cost_sources:
    - decl:NLAlib.LowRank.Oracle.rsi_oracleCost
    - decl:NLAlib.Ops.RealKernels.oracleCost_local
    - decl:NLAlib.LowRank.Oracle.reconstruct_oracleCost
    - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
::: end-implementation

{{ generated:implementation-source }}
