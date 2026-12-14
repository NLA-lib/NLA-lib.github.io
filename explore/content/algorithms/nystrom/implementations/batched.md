---
uid: 7a38be5a-d1c1-45d0-b1b1-9bdce61a8c93
kind: implementation
id: batched
algorithm: nystrom
title: One-pass symmetric Nyström
summary: Reuse the forward sketch on both sides of the approximation.
status: ready
order: 1
requires_certificate: NLAlib.LowRank.Oracle.nystrom_oracleCost
implementation_declarations:
- NLAlib.LowRank.Oracle.nystrom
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
label:
  if_declaration: NLAlib.LowRank.Oracle.nystrom_writes
  present: Main theorem
title:
  if_declaration: NLAlib.LowRank.Oracle.nystrom_writes
  present: Exact execution returns the Nyström approximation
input:
- name: $H$
  type: Hidden real symmetric positive semidefinite matrix of size $n\times n$
- name: $X$
  type: Stored starting block in $\mathbb R^{n\times\ell}$
output:
- name: $B$
  type: Dense real $n\times n$ approximation
algorithm: |-
  Submit $X$ once to obtain $Y=HX$. Set $P=X$ and $Z=Y$. Symmetry gives $H^\top X=Y$, so the same buffer supplies both outer factors in $Y(X^\top Y)^\dagger Y^\top$.

  **Reconstruction.** Form $G=P^\top Y$ and compute its thin SVD $G=U\Sigma V^\top$. For each singular value $\sigma_j$, set $W_j=0$ if $\sigma_j=0$ and $W_j=V_j/\sigma_j$ otherwise, where subscripts denote columns. Compute

  $$
  B=\bigl(Y(WU^\top)\bigr)Z^\top.
  $$

  The identity $WU^\top=G^\dagger$ holds even when $G$ is singular.
algorithm_sources:
- decl:NLAlib.LowRank.Oracle.nystrom
- decl:NLAlib.LowRank.Oracle.reconstruct
- decl:NLAlib.LowRank.Oracle.pseudoinverse
- decl:NLAlib.LowRank.Oracle.transpose
- decl:NLAlib.Ops.RealKernels.denseSpectralOracle
- decl:NLAlib.LowRank.Oracle.mul_conjTranspose_svdU_eq_pinv
- decl:NLAlib.LowRank.Oracle.reconstruction_eq_nystrom
models:
  exact:
    assumptions:
      if_declaration: NLAlib.LowRank.Oracle.nystrom_writes
      present: Assume the exact spectral and batched operator contracts for the same hidden matrix. Supply the stated starting blocks in live buffers and a separate output buffer with at least $nn$ real entries. The starts are fixed for the run and may be rank deficient. Assume $H$ is symmetric positive semidefinite.
    accuracy:
      if_declaration: NLAlib.LowRank.Oracle.nystrom_writes
      present: The run succeeds and writes $B=HX(X^\top HX)^\dagger X^\top H$ at offset zero. It leaves the tape position and every cell outside the output block unchanged.
    memory_notes:
      if_declaration: NLAlib.LowRank.Oracle.nystrom_writes
      present: For separate buffers, the starts require $n\ell$ real entries and the returned matrix requires $nn$. These sizes exclude other scratch and kernel workspace.
    sources:
      if_declaration: NLAlib.LowRank.Oracle.nystrom_writes
      present:
        - decl:NLAlib.LowRank.Oracle.nystrom_writes
        - decl:NLAlib.LowRank.Oracle.exactLocal_of_contracts
        - decl:NLAlib.Ops.RealKernels.Family.isBatchedOracle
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
      count: $1$
      guarantee: One forward batch supplies both factors.
    - name: Forward products
      count: $\ell$
      guarantee: One product per column submitted to $H$.
    - name: Adjoint products
      count: $0$
      guarantee: Symmetry lets the forward answers serve as adjoint images.
    - name: Local work
      count: No bound given
      guarantee: >-
        The SVD acts only on $G$. Dense products, copies and scalar operations contribute no queries. The query theorem gives no total arithmetic or peak storage bound.
    cost_sources:
    - decl:NLAlib.LowRank.Oracle.nystrom_oracleCost
    - decl:NLAlib.Ops.RealKernels.oracleCost_local
    - decl:NLAlib.LowRank.Oracle.reconstruct_oracleCost
    - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
::: end-implementation

{{ generated:implementation-source }}
