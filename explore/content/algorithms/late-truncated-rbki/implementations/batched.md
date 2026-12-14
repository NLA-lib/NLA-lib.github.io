---
uid: 26eca8c0-5291-42fb-bb30-60d65bbb9b99
kind: implementation
id: batched
algorithm: late-truncated-rbki
title: Block Krylov iteration with late rank truncation
summary: Compute the projection onto the block Krylov space, then take a local SVD of the completed matrix.
status: ready
order: 1
requires_certificate: NLAlib.LowRank.Oracle.truncatedRBKI_writes
implementation_declarations:
- NLAlib.LowRank.Oracle.truncatedRBKI
- NLAlib.LowRank.Oracle.truncate
- NLAlib.LowRank.Oracle.rbki
- NLAlib.LowRank.Oracle.rbkiSum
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
label: Main theorem
title: Exact late truncation of the projection onto the block Krylov space
input:
- name: $A$
  type: Hidden real matrix of size $m\times n$
- name: $X$
  type: Stored starting block in $\mathbb R^{n\times\ell}$
- name: $q$
  type: Number of Krylov blocks, $q\ge 0$ an integer
- name: $k$
  type: Nonnegative integer rank cap
output:
- name: $B$
  type: Dense real $m\times n$ approximation
algorithm: |-
  1. Start with $D_0=X$.
  2. For $j=0,\ldots,q-1$, query $Y_j=AD_j$, then $D_{j+1}=A^\top Y_j$.
  3. Concatenate $Y=[Y_0,\ldots,Y_{q-1}]$ and $Z=[D_1,\ldots,D_q]$. Set $P=Y$.

  The adjoint answers already supply $A^\top Y$. This is the two-space routine with the second start empty and all $q$ levels assigned to $X$. At $q=0$ both sketches have zero columns.

  **Reconstruction.** Form $G=P^\top Y$ and compute its thin SVD $G=U\Sigma V^\top$. For each singular value $\sigma_j$, set $W_j=0$ if $\sigma_j=0$ and $W_j=V_j/\sigma_j$ otherwise, where subscripts denote columns. Compute

  $$
  C=\bigl(Y(WU^\top)\bigr)Z^\top.
  $$

  The identity $WU^\top=G^\dagger$ holds even when $G$ is singular.

  **Late truncation.** Compute the thin SVD of the full $m\times n$ matrix $C$. With $h=\min(k,m,n)$, retain the first $h$ singular triples and form the dense product $B=U_h\Sigma_h V_h^\top$. For $k=0$ the product is zero. This step uses only $C$.
algorithm_sources:
- decl:NLAlib.LowRank.Oracle.truncatedRBKI
- decl:NLAlib.LowRank.Oracle.truncate
- decl:NLAlib.LowRank.Oracle.rbki
- decl:NLAlib.LowRank.Oracle.rbkiSum
- decl:NLAlib.LowRank.Oracle.reconstruct
- decl:NLAlib.LowRank.Oracle.pseudoinverse
- decl:NLAlib.LowRank.Oracle.transpose
- decl:NLAlib.Ops.RealKernels.denseSpectralOracle
- decl:NLAlib.LowRank.Oracle.mul_conjTranspose_svdU_eq_pinv
- decl:NLAlib.LowRank.Oracle.reconstruction_eq_rbkiSum
models:
  exact:
    assumptions: Assume the exact spectral and batched operator contracts for the same hidden matrix. Supply the stated starting blocks in live buffers and a separate output buffer with at least $mn$ real entries. The starts are fixed for the run and may be rank deficient.
    accuracy: Write $\Pi_D$ for the orthogonal projector onto the column space of $D$. Let $K_s(M,D)=[D,MD,\ldots,M^{s-1}D]$ with zero columns at $s=0$. Write $[C]_k$ for the truncation using the model’s chosen thin SVD. The run succeeds and writes $B=\left[\Pi_{A K_q(A^\top A,X)} A\right]_k$ at offset zero. It leaves the tape position and every cell outside the output block unchanged.
    memory_notes: For separate buffers, the starts require $n\ell$ real entries and the returned matrix requires $mn$. The completed approximation occupies another $mn$ scratch entries before truncation. These sizes exclude other scratch and kernel workspace.
    sources:
    - decl:NLAlib.LowRank.Oracle.truncatedRBKI_writes
    - decl:NLAlib.LowRank.Oracle.exactLocal_of_contracts
    - decl:NLAlib.Ops.RealKernels.Family.isBatchedOracle
    - decl:NLAlib.LowRank.Oracle.rbki_writes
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
      count: $2q$
      guarantee: Each of the $q$ levels uses a forward batch and a dependent adjoint batch.
    - name: Forward products
      count: $q\ell$
      guarantee: One product per column submitted to $A$.
    - name: Adjoint products
      count: $q\ell$
      guarantee: One product per column submitted to $A^\top$.
    - name: Local work
      count: No bound given
      guarantee: >-
        The two SVDs act on $G$ and the completed approximation $C$. Dense products, copies and scalar operations contribute no queries. The query theorem gives no total arithmetic or peak storage bound.
    cost_sources:
    - decl:NLAlib.LowRank.Oracle.truncatedRBKI_oracleCost
    - decl:NLAlib.LowRank.Oracle.truncate_oracleCost
    - decl:NLAlib.LowRank.Oracle.rbki_oracleCost
    - decl:NLAlib.Ops.RealKernels.oracleCost_local
    - decl:NLAlib.LowRank.Oracle.reconstruct_oracleCost
    - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
::: end-implementation

{{ generated:implementation-source }}
