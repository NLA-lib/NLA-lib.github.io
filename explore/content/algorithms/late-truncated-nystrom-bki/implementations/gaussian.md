---
uid: 5c4e3390-18f6-5cf5-b29e-ae3a21e6e883
kind: implementation
id: gaussian
algorithm: late-truncated-nystrom-bki
title: Block Krylov Nyström with late truncation · Gaussian tape
summary: Draw the starting block before the first query. Return two low-rank factors.
status: ready
order: 0
requires_certificate: NLAlib.LowRank.Gaussian.lateNystromBKIFactors_gaussian
implementation_declarations:
- NLAlib.LowRank.Gaussian.lateNystromBKIFactors
- NLAlib.LowRank.Gaussian.one
- NLAlib.LowRank.Gaussian.drawBlock
- NLAlib.Ops.sampleVector
- NLAlib.LowRank.Gaussian.includeCore
- NLAlib.LowRank.Oracle.lateNystromBKIFactors
- NLAlib.LowRank.Oracle.nystromBKIFactors
- NLAlib.LowRank.Oracle.factor
- NLAlib.SpectralKernels.pseudoinverse
- NLAlib.SpectralKernels.transpose
- NLAlib.LowRank.Oracle.compress
- NLAlib.LowRank.Oracle.liftFactors
arithmetic_models:
- id: exact
  analyses: [late-truncated-nystrom-bki/bounds]
  signature_routine: NLAlib.LowRank.Gaussian.lateNystromBKIFactors
  title: Exact real arithmetic with Gaussian tape and batched access
  guarantees: Draw independent standard normal words from the Gaussian stream. A forward batch returns $\mathbf{H}\mathbf{D}$ for the submitted block $\mathbf{D}$. For symmetric inputs this also equals $\mathbf{H}^{\mathsf{T}} \mathbf{D}$. Dense products and thin singular value decompositions are exact. Division is used only for nonzero singular values.
---

::: implementation
schema: implementation/v1
id: gaussian-factors
label: Main theorem
title: Factor product from Gaussian draws
procedure:
  input:
  - name: $\mathbf{H}$
    type: Hidden real symmetric positive semidefinite matrix of size $n\times n$
  - name: $\ell$
    type: Number of starting columns
  - name: $q$
    type: Number of Krylov blocks, $q\ge 0$ an integer
  - name: $k$
    type: Target rank, $k\ge 0$
  - name: $\tau$
    type: Random tape with an independent standard Gaussian stream
  output:
  - name: $\mathbf{U}$
    type: Left factor in $\mathbb{R}^{m\times h}$ at offset zero
  - name: $\mathbf{V}^{\mathsf{T}}$
    type: Transposed right factor in $\mathbb{R}^{h\times n}$ at offset $mh$
  algorithm: |-
    **Sample the start.** Fill $\mathbf{X}\in\mathbb{R}^{n\times\ell}$ column by column with the next $n\ell$ Gaussian draws.

    Set $m=n$. Use $a=b=q\ell$.

    1. Store $\mathbf{D}_0=\mathbf{X}$. For $j=0,\ldots,q-1$, query $\mathbf{D}_{j+1}=\mathbf{H}\mathbf{D}_j$ and append it to the buffer.
    2. Take $\mathbf{P}=[\mathbf{D}_0,\ldots,\mathbf{D}_{q-1}]$ and $\mathbf{Y}=[\mathbf{D}_1,\ldots,\mathbf{D}_q]$. Set $\mathbf{Z}=\mathbf{Y}$.

    Shifting the view by $\ell$ columns gives $\mathbf{H}\mathbf{P}$ without another pass. At $q=1$ this is ordinary Nyström. At $q=0$ the two views are empty.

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
  - decl:NLAlib.LowRank.Gaussian.lateNystromBKIFactors
  - decl:NLAlib.LowRank.Gaussian.one
  - decl:NLAlib.LowRank.Gaussian.drawBlock
  - decl:NLAlib.Ops.sampleVector
  - decl:NLAlib.LowRank.Gaussian.includeCore
  - decl:NLAlib.LowRank.Oracle.lateNystromBKIFactors
  - decl:NLAlib.LowRank.Oracle.nystromBKIFactors
  - decl:NLAlib.LowRank.Oracle.factor
  - decl:NLAlib.SpectralKernels.pseudoinverse
  - decl:NLAlib.SpectralKernels.transpose
  - decl:NLAlib.LowRank.Oracle.compress
  - decl:NLAlib.LowRank.Oracle.liftFactors
  - decl:NLAlib.Ops.RealKernels.denseSpectralOracle
models:
  exact:
    contract:
      model_note: Only batched queries can read $\mathbf{H}$. The routine samples its own start. The execution guarantee
        holds for every tape. Local operations use exact real scalars, zero tests, dense products and thin SVD on stored
        matrices.
      certified_model:
        profile: dense-spectral-batched-sampled
        algorithm: NLAlib.LowRank.Gaussian.Certification.lateNystromBKIAlgorithm
      operation_guarantees: |-
        For local arithmetic, charge $2xyz$ for an $x\times y$ by $y\times z$ product and $\mathsf{S}(x,y)$ for the supplied cost of a thin SVD. Each scalar multiply or divide costs one. Copies, tests, constants and oracle calls contribute zero to this arithmetic total.

        One Gaussian tape read costs $w$ units. The sampling charge is separate from local arithmetic and matrix products.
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
        count: $q$
        guarantee: Each new power needs the preceding answer. The shifted view needs no query.
      - name: Forward products
        count: $q\ell$
        guarantee: One product per column submitted to $\mathbf{H}$.
      - name: Adjoint products
        count: $0$
        guarantee: Symmetry lets the forward answers serve as adjoint images.
      - name: Gaussian draws
        count: $n\ell$
        guarantee: The sampling charge is $w(n\ell)$. No matrix pass is needed.
      - name: Local arithmetic
        count: $\mathsf{F}+\mathsf{C}$
        guarantee: Upper bound under the stated kernel prices.
    space:
      storage:
      - name: Output entries
        count: $(m+n)h$
        details: Both factors share one buffer.
      - name: Peak scratch entries
        count: $n\ell+(m+n)b+\max(\mathsf{J},\mathsf{L})$
        details: Includes the sampled blocks and work buffers of the deterministic solve.
      memory_notes: The sampled blocks occupy $n\ell$ scratch entries throughout the solve. The shared factor routine
        needs $\mathsf{P}=mb+2ab+(2a+2b+1)t$ scratch entries, including the guarded inverse. The initial stage needs
        $\mathsf{J}=(q+1)n\ell+\mathsf{P}$. Compression needs $\mathsf{L}=(2m+2b+n+1)u+(u+n+1)v+uh$. Both stages share
        scratch beyond the temporary pair of factors. The peak counts explicitly allocated real entries. The returned
        pair and private workspace inside primitive calls are excluded. If a dense matrix is needed, [multiply the packed
        factors](/explore/library/declarations/NLAlib.LowRank.Oracle.materializeFactors/) separately. This costs $2mnh$
        additional operations and $mn$ output entries, with no further queries.
    evidence:
      cost_sources:
      - decl:NLAlib.LowRank.Gaussian.lateNystromBKIFactors_budget
      - decl:NLAlib.LowRank.Gaussian.budgetCost_prices
      - decl:NLAlib.LowRank.Gaussian.Budget.exec
      - decl:NLAlib.LowRank.Gaussian.price
      - decl:NLAlib.LowRank.Gaussian.one_budget
      - decl:NLAlib.LowRank.Oracle.lateNystromBKIFactors_oracleCost
      - decl:NLAlib.LowRank.Oracle.lateNystromBKIFactors_resources
      - decl:NLAlib.SpectralKernels.arithmeticPrice
      - decl:NLAlib.LowRank.Oracle.factor_resources
      - decl:NLAlib.SpectralKernels.pseudoinverse_resources
      - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
      - decl:NLAlib.Ops.exec_within
      - decl:NLAlib.LowRank.Oracle.nystromBKIFactors_resources
      - decl:NLAlib.LowRank.Oracle.compress_resources
      - decl:NLAlib.LowRank.Oracle.liftFactors_resources
      - decl:NLAlib.LowRank.Oracle.materializeFactors_resources
      - decl:NLAlib.LowRank.Oracle.materializeFactors_oracleCost
      - decl:NLAlib.LowRank.Oracle.materializeFactors_writes
    result:
      assumptions: Assume exact local kernels and exact batch responses for the same hidden matrix. Provide an output
        buffer of at least $(m+n)h$ real entries. The starting blocks may be rank deficient. Fix the oracle, initial
        memory and cursor independently of the draws. The distributional statement assumes independent standard normal
        entries on the Gaussian stream.
      accuracy: |-
        Let $\mathbf{K}_s(\mathbf{M},\mathbf{D})=[\mathbf{D},\mathbf{M}\mathbf{D},\ldots,\mathbf{M}^{s-1}\mathbf{D}]$ with zero columns at $s=0$. Take $\mathbf{D}=\mathbf{K}_q(\mathbf{H},\mathbf{X})$. Let $\mathbf{B}=\mathbf{H}\mathbf{D}(\mathbf{D}^{\mathsf{T}} \mathbf{H}\mathbf{D})^\dagger \mathbf{D}^{\mathsf{T}} \mathbf{H}$. The run returns factors whose product $\mathbf{U}\mathbf{V}^{\mathsf{T}}$ minimizes $\|\mathbf{B}-\mathbf{D}\|_{\mathsf{F}}$ over $\operatorname{rank}(\mathbf{D})\le k$. At a tie the compressed SVD can select a different minimizer from a full SVD. The cursor advances by $n\ell$ positions. Cells outside the output block are preserved.

        **Gaussian error bound.** For positive semidefinite $\mathbf{H}$, $\ell\ge k+2$, $\eta>0$, $q\ge1$, write $E=(1+\eta)^2\sigma_{k+1}(\mathbf{H})+c\frac{k}{\ell-k-1}\|\mathbf{H}-[\mathbf{H}]_k\|_*$ with $c=4\exp(-8(q-1)\sqrt{\eta/(2+\eta)})$. The expected spectral error is at most $\sigma_{k+1}(\mathbf{H})+2E$ for a measurable cut. Singular values here start at index one.
      finite_execution:
        source: decl:NLAlib.LowRank.Gaussian.Certification.lateNystromBKI_checked
        statement: The checked program terminates with the stated output under its model contracts. For a finite backend,
          size admission, legal initial words, the primitive contracts and sufficient payload and instruction limits
          give the same guarantee. The program budget includes control and workspace at the supplied prices.
      sources:
      - decl:NLAlib.LowRank.Gaussian.lateNystromBKIFactors_gaussian
      - decl:NLAlib.LowRank.Gaussian.integral_specNorm_sub_lateNystromBKIFactors_le
      - decl:NLAlib.LowRank.Gaussian.lateNystromBKIFactors_writes
      - decl:NLAlib.LowRank.Gaussian.hasLaw_block
      - decl:NLAlib.LowRank.Gaussian.best_result_of_writes
      - decl:NLAlib.Ops.sampleVector_writes
      - decl:NLAlib.LowRank.Oracle.lateNystromBKIFactors_writes
      - decl:NLAlib.LowRank.Oracle.Factored
      - decl:NLAlib.LowRank.Oracle.factor_writes
      - decl:NLAlib.SpectralKernels.pseudoinverse_writes
      - decl:NLAlib.SpectralKernels.exactLocal_of_contracts
      - decl:NLAlib.Ops.RealKernels.Family.isBatchedOracle
      - decl:NLAlib.LowRank.Oracle.nystromBKIFactors_writes
      - decl:NLAlib.LowRank.Oracle.compress_writes
      - decl:NLAlib.LowRank.Oracle.best_lift
      - decl:NLAlib.LowRank.Oracle.BestFactors
::: end-implementation

{{ generated:implementation-source }}
