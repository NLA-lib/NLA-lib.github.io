---
uid: 836ddef8-9403-41b6-836e-a11d03ab6d40
kind: implementation
id: truncated-batched
algorithm: rbki-sum
title: Two-space projection with rank truncation
summary: Truncate the dense two-space projection without further queries.
status: ready
order: 2
requires_certificate: NLAlib.LowRank.Oracle.truncatedRBKISum_oracleCost
implementation_declarations:
- NLAlib.LowRank.Oracle.truncatedRBKISum
- NLAlib.LowRank.Oracle.rbkiSum
- NLAlib.LowRank.Oracle.reconstruct
- NLAlib.LowRank.Oracle.pseudoinverse
- NLAlib.LowRank.Oracle.transpose
- NLAlib.LowRank.Oracle.truncate
arithmetic_models:
- id: exact
  custom_model: true
  title: Exact real arithmetic with batched matrix access
  guarantees: >-
    A forward batch returns $AD$ for the submitted block $D$. An adjoint batch returns $A^\top D$. In a joint batch both inputs are fixed before either answer is available. Dense products and thin singular value decompositions are exact. Division is used only for nonzero singular values.
---

::: implementation
id: truncated-batched-queries
label:
  if_declaration: NLAlib.LowRank.Oracle.truncatedRBKISum_writes
  present: Main theorem
title:
  if_declaration: NLAlib.LowRank.Oracle.truncatedRBKISum_writes
  present: Exact late truncation of the projection onto the sum of the two spaces
input:
- name: $A$
  type: Hidden real matrix of size $m\times n$
- name: $X$
  type: Stored starting block in $\mathbb R^{n\times\ell}$
- name: $S$
  type: Second stored start in $\mathbb R^{n\times p}$
- name: $r,d$
  type: Nonnegative integer counts of shared and additional levels
- name: $k$
  type: Nonnegative integer rank cap
output:
- name: $B$
  type: Dense real $m\times n$ approximation
algorithm: |-
  1. Pack $D=[S,X]$. Start empty column lists $Y$ and $Z$.
  2. For $r$ levels, query $F=AD$, then $T=A^\top F$. Append $F$ to $Y$ and $T$ to $Z$. Replace $D$ by $T$.
  3. Keep only the last $\ell$ columns of $D$. Repeat step 2 for $d$ more levels on this narrower block.
  4. Set $P=Y$. The columns of $Z=A^\top Y$ follow the same order as those of $Y$.

  The two runs contribute $rp$ and $(r+d)\ell$ columns. When $r=0$, the $X$ run starts directly at $X$.

  **Reconstruction.** Form $G=P^\top Y$ and compute its thin SVD $G=U\Sigma V^\top$. For each singular value $\sigma_j$, set $W_j=0$ if $\sigma_j=0$ and $W_j=V_j/\sigma_j$ otherwise, where subscripts denote columns. Compute

  $$
  C=\bigl(Y(WU^\top)\bigr)Z^\top.
  $$

  The identity $WU^\top=G^\dagger$ holds even when $G$ is singular.

  Finally compute a thin SVD $C=L\Sigma R^\top$ of the full $m\times n$ approximation. For $h=\min(k,m,n)$, scale the first $h$ columns of $L$ by their singular values and multiply by the transpose of the first $h$ columns of $R$. Return the dense product $B$, which is zero when $k=0$.
algorithm_sources:
- decl:NLAlib.LowRank.Oracle.truncatedRBKISum
- decl:NLAlib.LowRank.Oracle.rbkiSum
- decl:NLAlib.LowRank.Oracle.reconstruct
- decl:NLAlib.LowRank.Oracle.pseudoinverse
- decl:NLAlib.LowRank.Oracle.transpose
- decl:NLAlib.LowRank.Oracle.truncate
- decl:NLAlib.Ops.RealKernels.denseSpectralOracle
- decl:NLAlib.LowRank.Oracle.mul_conjTranspose_svdU_eq_pinv
- decl:NLAlib.LowRank.Oracle.reconstruction_eq_rbkiSum
- decl:NLAlib.LowRank.Oracle.mul_conjTranspose_svdV_eq_truncatedSVD
models:
  exact:
    assumptions:
      if_declaration: NLAlib.LowRank.Oracle.truncatedRBKISum_writes
      present: Assume the exact spectral and batched operator contracts for the same hidden matrix. Supply the stated starting blocks in live buffers and a separate output buffer with at least $mn$ real entries. The starts are fixed for the run and may be rank deficient.
    accuracy:
      if_declaration: NLAlib.LowRank.Oracle.truncatedRBKISum_writes
      present: Write $\Pi_D$ for the orthogonal projector onto the column space of $D$. Let $K_s(M,D)=[D,MD,\ldots,M^{s-1}D]$ with zero columns at $s=0$. Write $[C]_k$ for the truncation using the model’s chosen thin SVD. The run succeeds and writes $B=\left[\Pi_{A[K_{r+d}(A^\top A,X),\,K_r(A^\top A,S)]} A\right]_k$ at offset zero. It leaves the tape position and every cell outside the output block unchanged.
    memory_notes:
      if_declaration: NLAlib.LowRank.Oracle.truncatedRBKISum_writes
      present: For separate buffers, the starts require $n\ell+np$ real entries and the returned matrix requires $mn$. The completed approximation occupies another $mn$ scratch entries before truncation. These sizes exclude other scratch and kernel workspace.
    sources:
      if_declaration: NLAlib.LowRank.Oracle.truncatedRBKISum_writes
      present:
        - decl:NLAlib.LowRank.Oracle.truncatedRBKISum_writes
        - decl:NLAlib.LowRank.Oracle.exactLocal_of_contracts
        - decl:NLAlib.Ops.RealKernels.Family.isBatchedOracle
        - decl:NLAlib.LowRank.Oracle.rbkiSum_writes
        - decl:NLAlib.LowRank.Oracle.truncate_writes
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
      count: $2(r+d)$
      guarantee: Each of the $r$ shared levels has width $p+\ell$. The remaining $d$ levels have width $\ell$. Each level takes two passes.
    - name: Forward products
      count: $rp+(r+d)\ell$
      guarantee: One product per column submitted to $A$.
    - name: Adjoint products
      count: $rp+(r+d)\ell$
      guarantee: One product per column submitted to $A^\top$.
    - name: Local work
      count: No bound given
      guarantee: >-
        The additional SVD of the full approximation and the final rank reduction also use stored data. Dense products, copies and scalar operations contribute no queries. The query theorem gives no total arithmetic or peak storage bound.
    cost_sources:
    - decl:NLAlib.LowRank.Oracle.truncatedRBKISum_oracleCost
    - decl:NLAlib.Ops.RealKernels.oracleCost_local
    - decl:NLAlib.LowRank.Oracle.reconstruct_oracleCost
    - decl:NLAlib.LowRank.Oracle.truncate_oracleCost
    - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
::: end-implementation

{{ generated:implementation-source }}
