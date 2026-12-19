---
uid: 828ca4c7-a25d-4874-bef6-2ddb7dd6631e
kind: implementation
id: batched
algorithm: late-truncated-rsi
title: Subspace iteration with late truncation
summary: Compress the completed factors without another oracle pass.
status: ready
order: 1
requires_certificate: NLAlib.LowRank.Oracle.lateRSIFactors_resources
implementation_declarations:
- NLAlib.LowRank.Oracle.lateRSIFactors
- NLAlib.LowRank.Oracle.rsiFactors
- NLAlib.LowRank.Oracle.rsvdFactors
- NLAlib.LowRank.batchedRSVD
- NLAlib.LowRank.Oracle.factor
- NLAlib.SpectralKernels.pseudoinverse
- NLAlib.SpectralKernels.transpose
- NLAlib.LowRank.Oracle.compress
- NLAlib.LowRank.Oracle.liftFactors
arithmetic_models:
- id: exact
  analyses: [late-truncated-rsi/bounds]
  signature_routine: NLAlib.LowRank.Oracle.lateRSIFactors
  title: Exact real arithmetic with batched matrix access
  guarantees: A forward batch returns $\mathbf{A}\mathbf{D}$ for the submitted block $\mathbf{D}$. An adjoint batch returns $\mathbf{A}^{\mathsf{T}} \mathbf{D}$. In a joint batch both inputs are fixed before either answer is available. Dense products and thin singular value decompositions are exact. Division is used only for nonzero singular values.
---

::: implementation
schema: implementation/v1
id: batched-factors
label: Main theorem
title: Best rank-limited approximation of the completed estimator
procedure:
  input:
  - name: $\mathbf{A}$
    type: Hidden real matrix of size $m\times n$
  - name: $\mathbf{X}$
    type: Stored starting block in $\mathbb{R}^{n\times\ell}$
  - name: $q$
    type: Number of power steps, $q\ge 0$ an integer
  - name: $k$
    type: Target rank, $k\ge 0$
  output:
  - name: $\mathbf{U}$
    type: Left factor in $\mathbb{R}^{m\times h}$ at offset zero
  - name: $\mathbf{V}^{\mathsf{T}}$
    type: Transposed right factor in $\mathbb{R}^{h\times n}$ at offset $mh$
  algorithm: |-
    Use $a=b=\ell$.

    1. Copy $\mathbf{X}$ into $\mathbf{D}$.
    2. Repeat $q$ times. Query $\mathbf{F}=\mathbf{A}\mathbf{D}$, then overwrite $\mathbf{D}$ with $\mathbf{A}^{\mathsf{T}} \mathbf{F}$.
    3. With $\mathbf{D}=(\mathbf{A}^{\mathsf{T}} \mathbf{A})^q\mathbf{X}$, query $\mathbf{Y}=\mathbf{A}\mathbf{D}$, set $\mathbf{P}=\mathbf{Y}$ and query $\mathbf{Z}=\mathbf{A}^{\mathsf{T}} \mathbf{Y}$.

    Only the last pair enters the reconstruction. At $q=0$ the routine is ordinary randomized SVD.

    **Form the factors.** Compute $\mathbf{G}=\mathbf{P}^{\mathsf{T}} \mathbf{Y}$ and use its thin SVD to invert only nonzero singular values. Set
    $$
    \mathbf{L}=\mathbf{Y}\mathbf{G}^\dagger,\qquad \mathbf{R}=\mathbf{Z}^{\mathsf{T}}.
    $$

    **Compress the factors.** Let $u=\min(m,b)$, $v=\min(u,n)$ and $h=\min(k,v)$. Take the thin left singular frame $\mathbf{Q}$ of $\mathbf{L}$ and form $\mathbf{C}=(\mathbf{Q}^{\mathsf{T}} \mathbf{L})\mathbf{R}$. From the thin SVD of $\mathbf{C}$, take the first $h$ right singular vectors $\mathbf{W}_h$. Return
    $$
    \mathbf{U}=\mathbf{Q}(\mathbf{C}\mathbf{W}_h),\qquad \mathbf{V}^{\mathsf{T}}=\mathbf{W}_h^{\mathsf{T}}.
    $$
    The second SVD acts on a $u\times n$ matrix. Neither stage multiplies the two full factors together.
  algorithm_sources:
  - decl:NLAlib.LowRank.Oracle.lateRSIFactors
  - decl:NLAlib.LowRank.Oracle.rsiFactors
  - decl:NLAlib.LowRank.Oracle.rsvdFactors
  - decl:NLAlib.LowRank.batchedRSVD
  - decl:NLAlib.LowRank.Oracle.factor
  - decl:NLAlib.SpectralKernels.pseudoinverse
  - decl:NLAlib.SpectralKernels.transpose
  - decl:NLAlib.LowRank.Oracle.compress
  - decl:NLAlib.LowRank.Oracle.liftFactors
  - decl:NLAlib.Ops.RealKernels.denseSpectralOracle
models:
  exact:
    contract:
      model_note: Only batched queries can read $\mathbf{A}$. The caller supplies the starting blocks in column-major
        order, including any random draws. Local operations use exact real scalars, zero tests, dense products and thin
        SVD on stored matrices.
      certified_model:
        profile: dense-spectral-batched
        algorithm: NLAlib.LowRank.Oracle.Certification.lateRSIAlgorithm
      operation_guarantees: For local arithmetic, charge $2xyz$ for an $x\times y$ by $y\times z$ product and $\mathsf{S}(x,y)$
        for the supplied cost of a thin SVD. Each scalar multiply or divide costs one. Copies, tests, constants and oracle
        calls contribute zero to this arithmetic total.
    work:
      cost: |-
        For the $b\times a$ cross sketch, put $t=\min(a,b)$. The local work bound for forming the factors is
        $$
        \mathsf{F}=4mab+\mathsf{S}(b,a)+at+2atb.
        $$
        The term $at$ bounds the guarded divisions.

        Compression adds
        $$
        \mathsf{C}=\mathsf{S}(m,b)+2umb+2ubn+\mathsf{S}(u,n)+2unh+2muh.
        $$
      operations:
      - name: Passes
        count: $2(q+1)$
        guarantee: Each of the $q$ power steps and the final projection needs two successive batches.
      - name: Forward products
        count: $(q+1)\ell$
        guarantee: One product per column submitted to $\mathbf{A}$.
      - name: Adjoint products
        count: $(q+1)\ell$
        guarantee: One product per column submitted to $\mathbf{A}^{\mathsf{T}}$.
      - name: Local arithmetic
        count: $\mathsf{F}+\mathsf{C}$
        guarantee: Upper bound under the stated kernel prices.
    space:
      storage:
      - name: Output entries
        count: $(m+n)h$
        details: Both factors share one buffer.
      - name: Peak scratch entries
        count: $(m+n)b+\max(\mathsf{J},\mathsf{L})$
        details: Additional storage for the routine.
      memory_notes: The shared factor routine needs $\mathsf{P}=mb+2ab+(2a+2b+1)t$ scratch entries, including the guarded
        inverse. The initial stage needs $\mathsf{J}=2(m+n)\ell+\mathsf{P}$. Compression needs $\mathsf{L}=(2m+2b+n+1)u+(u+n+1)v+uh$.
        Both stages share scratch beyond the temporary pair of factors. The peak counts explicitly allocated real entries.
        Input buffers, the returned pair and private workspace inside primitive calls are excluded. If a dense matrix
        is needed, [multiply the packed factors](/explore/library/declarations/NLAlib.LowRank.Oracle.materializeFactors/)
        separately. This costs $2mnh$ additional operations and $mn$ output entries, with no further queries.
    evidence:
      cost_sources:
      - decl:NLAlib.LowRank.Oracle.lateRSIFactors_oracleCost
      - decl:NLAlib.LowRank.Oracle.lateRSIFactors_resources
      - decl:NLAlib.SpectralKernels.arithmeticPrice
      - decl:NLAlib.LowRank.Oracle.factor_resources
      - decl:NLAlib.SpectralKernels.pseudoinverse_resources
      - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
      - decl:NLAlib.Ops.exec_within
      - decl:NLAlib.LowRank.Oracle.rsiFactors_resources
      - decl:NLAlib.LowRank.Oracle.compress_resources
      - decl:NLAlib.LowRank.Oracle.liftFactors_resources
      - decl:NLAlib.LowRank.Oracle.materializeFactors_resources
      - decl:NLAlib.LowRank.Oracle.materializeFactors_oracleCost
      - decl:NLAlib.LowRank.Oracle.materializeFactors_writes
    result:
      assumptions: Assume exact local kernels and exact batch responses for the same hidden matrix. Supply the stated
        inputs in live buffers and a separate output buffer of at least $(m+n)h$ real entries. The starting blocks may
        be rank deficient.
      accuracy: Write $\mathbf{P}_{\mathbf{D}}$ for the orthogonal projector onto the column space of $\mathbf{D}$. Let
        $\mathbf{B}=\mathbf{P}_{\mathbf{A}(\mathbf{A}^{\mathsf{T}} \mathbf{A})^q\mathbf{X}} \mathbf{A}$. The run returns
        factors whose product $\mathbf{U}\mathbf{V}^{\mathsf{T}}$ minimizes $\|\mathbf{B}-\mathbf{D}\|_{\mathsf{F}}$
        over $\operatorname{rank}(\mathbf{D})\le k$. At a tie the compressed SVD can select a different minimizer from
        a full SVD. The tape position and all cells outside the output block are unchanged.
      finite_execution:
        source: decl:NLAlib.LowRank.Oracle.Certification.lateRSI_checked
        statement: The checked program terminates with the stated output under its model contracts. For a finite backend,
          size admission, legal initial words, the primitive contracts and sufficient payload and instruction limits
          give the same guarantee. The program budget includes control and workspace at the supplied prices.
      sources:
      - decl:NLAlib.LowRank.Oracle.lateRSIFactors_writes
      - decl:NLAlib.LowRank.Oracle.Factored
      - decl:NLAlib.LowRank.Oracle.factor_writes
      - decl:NLAlib.SpectralKernels.pseudoinverse_writes
      - decl:NLAlib.SpectralKernels.exactLocal_of_contracts
      - decl:NLAlib.Ops.RealKernels.Family.isBatchedOracle
      - decl:NLAlib.LowRank.Oracle.rsiFactors_writes
      - decl:NLAlib.LowRank.Oracle.compress_writes
      - decl:NLAlib.LowRank.Oracle.best_lift
      - decl:NLAlib.LowRank.Oracle.BestFactors
::: end-implementation

{{ generated:implementation-source }}
