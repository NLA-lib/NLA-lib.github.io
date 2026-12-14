---
uid: 0cd8e7eb-e0b6-4e50-bbec-254dcf7155fb
kind: implementation
id: batched
algorithm: late-truncated-nystrom-bki
title: Nyström block Krylov iteration with late rank truncation
summary: Compute Nyström on the full Krylov sketch, then take a local SVD of the completed matrix.
status: ready
order: 1
requires_certificate: NLAlib.LowRank.Oracle.truncatedNystromBKI_writes
implementation_declarations:
- NLAlib.LowRank.Oracle.truncatedNystromBKI
- NLAlib.LowRank.Oracle.truncate
- NLAlib.LowRank.Oracle.nystromBKI
- NLAlib.LowRank.Oracle.reconstruct
- NLAlib.LowRank.Oracle.pseudoinverse
- NLAlib.LowRank.Oracle.transpose
arithmetic_models:
- id: exact
  custom_model: true
  title: Exact real arithmetic with batched matrix access
  guarantees: >-
    A forward batch returns $HD$ for the submitted block $D$. For symmetric inputs this also equals $H^\top D$. Dense products and thin singular value decompositions are exact. Division is used only for nonzero singular values.
---

::: implementation
id: batched-queries
label: Main theorem
title: Exact late truncation of Nyström on the full Krylov sketch
input:
- name: $H$
  type: Hidden real symmetric positive semidefinite matrix of size $n\times n$
- name: $X$
  type: Stored starting block in $\mathbb R^{n\times\ell}$
- name: $q$
  type: Number of Krylov blocks, $q\ge 0$ an integer
- name: $k$
  type: Nonnegative integer rank cap
output:
- name: $B$
  type: Dense real $n\times n$ approximation
algorithm: |-
  1. Store $D_0=X$. For $j=0,\ldots,q-1$, query $D_{j+1}=HD_j$ and append it to the buffer.
  2. Take $P=[D_0,\ldots,D_{q-1}]$ and $Y=[D_1,\ldots,D_q]$. Set $Z=Y$.

  Shifting the view by $\ell$ columns gives $HP$ without another pass. At $q=1$ this is ordinary Nyström. At $q=0$ the two views are empty.

  **Reconstruction.** Form $G=P^\top Y$ and compute its thin SVD $G=U\Sigma V^\top$. For each singular value $\sigma_j$, set $W_j=0$ if $\sigma_j=0$ and $W_j=V_j/\sigma_j$ otherwise, where subscripts denote columns. Compute

  $$
  C=\bigl(Y(WU^\top)\bigr)Z^\top.
  $$

  The identity $WU^\top=G^\dagger$ holds even when $G$ is singular.

  **Late truncation.** Compute the thin SVD of the full $n\times n$ matrix $C$. With $h=\min(k,n,n)$, retain the first $h$ singular triples and form the dense product $B=U_h\Sigma_h V_h^\top$. For $k=0$ the product is zero. This step uses only $C$.
algorithm_sources:
- decl:NLAlib.LowRank.Oracle.truncatedNystromBKI
- decl:NLAlib.LowRank.Oracle.truncate
- decl:NLAlib.LowRank.Oracle.nystromBKI
- decl:NLAlib.LowRank.Oracle.reconstruct
- decl:NLAlib.LowRank.Oracle.pseudoinverse
- decl:NLAlib.LowRank.Oracle.transpose
- decl:NLAlib.Ops.RealKernels.denseSpectralOracle
- decl:NLAlib.LowRank.Oracle.mul_conjTranspose_svdU_eq_pinv
- decl:NLAlib.LowRank.Oracle.reconstruction_eq_nystrom
models:
  exact:
    assumptions: Assume the exact spectral and batched operator contracts for the same hidden matrix. Supply the stated starting blocks in live buffers and a separate output buffer with at least $nn$ real entries. The starts are fixed for the run and may be rank deficient. Assume $H$ is symmetric positive semidefinite.
    accuracy: Let $K_s(M,D)=[D,MD,\ldots,M^{s-1}D]$ with zero columns at $s=0$. Take $D=K_q(H,X)$. Write $[C]_k$ for the truncation using the model’s chosen thin SVD. The run succeeds and writes $B=\left[HD(D^\top HD)^\dagger D^\top H\right]_k$ at offset zero. It leaves the tape position and every cell outside the output block unchanged.
    memory_notes: For separate buffers, the starts require $n\ell$ real entries and the returned matrix requires $nn$. The completed approximation occupies another $nn$ scratch entries before truncation. These sizes exclude other scratch and kernel workspace.
    sources:
    - decl:NLAlib.LowRank.Oracle.truncatedNystromBKI_writes
    - decl:NLAlib.LowRank.Oracle.exactLocal_of_contracts
    - decl:NLAlib.Ops.RealKernels.Family.isBatchedOracle
    - decl:NLAlib.LowRank.Oracle.nystromBKI_writes
    - decl:NLAlib.LowRank.Oracle.truncate_writes
    - decl:NLAlib.LowRank.Oracle.reconstruct_writes
    - decl:NLAlib.LowRank.Oracle.pseudoinverse_writes
    model_note: >-
      Only batched queries can read $H$. The caller supplies the starting blocks in column-major order, including any random draws. Local operations use exact real scalars, zero tests, dense products and thin SVD on stored matrices.
    model_definition: |-
      The [spectral oracle model](/explore/library/declarations/NLAlib.Ops.RealKernels.denseSpectralOracle/) extends dense spectral arithmetic with three kinds of batch. For forward width $a$ and adjoint width $b$, the charges below are ordered as (passes, forward products, adjoint products).

      - A forward batch returns $HD$ and costs $(1,a,0)$.
      - An adjoint batch returns $H^\top E$ and costs $(1,0,b)$.
      - A joint batch takes both $D$ and $E$ before returning either answer. It costs $(1,a,b)$.

      Stored matrix products, thin SVD, scalar copies, constants, multiplication, guarded division and zero tests are exact. They cost $(0,0,0)$ in these units. The model prices work and scratch separately for each kernel and its dimensions.
    cost: >-
      Each batch costs one pass, even at width zero. Each submitted column counts as one product in its direction. The bounds below cover successful executions.
    operations:
    - name: Passes
      count: $q$
      guarantee: Each new power needs the preceding answer. The shifted view needs no query.
    - name: Forward products
      count: $q\ell$
      guarantee: One product per column submitted to $H$.
    - name: Adjoint products
      count: $0$
      guarantee: Symmetry lets the forward answers serve as adjoint images.
    - name: Local work
      count: No bound given
      guarantee: >-
        The two SVDs act on $G$ and the completed approximation $C$. Dense products, copies and scalar operations contribute no queries. The query theorem gives no total arithmetic or peak storage bound.
    cost_sources:
    - decl:NLAlib.LowRank.Oracle.truncatedNystromBKI_oracleCost
    - decl:NLAlib.LowRank.Oracle.truncate_oracleCost
    - decl:NLAlib.LowRank.Oracle.nystromBKI_oracleCost
    - decl:NLAlib.Ops.RealKernels.oracleCost_local
    - decl:NLAlib.LowRank.Oracle.reconstruct_oracleCost
    - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
::: end-implementation

{{ generated:implementation-source }}
