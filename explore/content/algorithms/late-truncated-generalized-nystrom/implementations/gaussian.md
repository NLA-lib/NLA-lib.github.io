---
uid: 1b4b5f6d-bc41-5d15-a5d1-b3aa8b17eaa5
kind: implementation
id: gaussian
algorithm: late-truncated-generalized-nystrom
title: Generalized Nyström with late truncation · Gaussian tape
summary: Draw two independent sketches before the first query. Return two low-rank factors.
status: ready
order: 0
requires_certificate: NLAlib.LowRank.Gaussian.lateGNFactors_gaussian
implementation_declarations:
- NLAlib.LowRank.Gaussian.lateGNFactors
- NLAlib.LowRank.Gaussian.two
- NLAlib.LowRank.Gaussian.drawBlock
- NLAlib.Ops.sampleVector
- NLAlib.LowRank.Gaussian.includeCore
- NLAlib.LowRank.Oracle.lateGNFactors
- NLAlib.LowRank.Oracle.generalizedNystromFactors
- NLAlib.LowRank.batchedGeneralizedNystrom
- NLAlib.LowRank.Oracle.factor
- NLAlib.SpectralKernels.pseudoinverse
- NLAlib.SpectralKernels.transpose
- NLAlib.LowRank.Oracle.compress
- NLAlib.LowRank.Oracle.liftFactors
arithmetic_models:
- id: exact
  analyses: [late-truncated-generalized-nystrom/bounds]
  signature_routine: NLAlib.LowRank.Gaussian.lateGNFactors
  title: Exact real arithmetic with Gaussian tape and batched access
  guarantees: Draw independent standard normal words from the Gaussian stream. A forward batch returns $\mathbf{A}\mathbf{D}$ for the submitted block $\mathbf{D}$. An adjoint batch returns $\mathbf{A}^{\mathsf{T}} \mathbf{D}$. In a joint batch both inputs are fixed before either answer is available. Dense products and thin singular value decompositions are exact. Division is used only for nonzero singular values.
---

::: implementation
schema: implementation/v1
id: gaussian-factors
label: Main theorem
title: Factor product from Gaussian draws
procedure:
  input:
  - name: $\mathbf{A}$
    type: Hidden real matrix of size $m\times n$
  - name: $\ell$
    type: Number of starting columns
  - name: $p$
    type: Number of columns in the second sketch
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
    **Sample the start.** Fill $\mathbf{X}\in\mathbb{R}^{n\times\ell}$ column by column with the next $n\ell$ Gaussian draws. Use the next $mp$ positions for $\mathbf{P}\in\mathbb{R}^{m\times p}$. Disjoint windows give independent sketches under the tape law.

    Use $a=\ell$ and $b=p$.

    Fix $\mathbf{X}$ and $\mathbf{P}$ before reading either answer. Submit them in one joint batch to obtain $\mathbf{Y}=\mathbf{A}\mathbf{X}$ and $\mathbf{Z}=\mathbf{A}^{\mathsf{T}} \mathbf{P}$. The cross product $\mathbf{P}^{\mathsf{T}} \mathbf{Y}$ has size $p\times\ell$, so the two sketch widths can differ.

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
  - decl:NLAlib.LowRank.Gaussian.lateGNFactors
  - decl:NLAlib.LowRank.Gaussian.two
  - decl:NLAlib.LowRank.Gaussian.drawBlock
  - decl:NLAlib.Ops.sampleVector
  - decl:NLAlib.LowRank.Gaussian.includeCore
  - decl:NLAlib.LowRank.Oracle.lateGNFactors
  - decl:NLAlib.LowRank.Oracle.generalizedNystromFactors
  - decl:NLAlib.LowRank.batchedGeneralizedNystrom
  - decl:NLAlib.LowRank.Oracle.factor
  - decl:NLAlib.SpectralKernels.pseudoinverse
  - decl:NLAlib.SpectralKernels.transpose
  - decl:NLAlib.LowRank.Oracle.compress
  - decl:NLAlib.LowRank.Oracle.liftFactors
  - decl:NLAlib.Ops.RealKernels.denseSpectralOracle
models:
  exact:
    contract:
      model_note: Only batched queries can read $\mathbf{A}$. The routine samples its own start. The execution guarantee
        holds for every tape. Local operations use exact real scalars, zero tests, dense products and thin SVD on stored
        matrices.
      certified_model:
        profile: dense-spectral-batched-sampled
        algorithm: NLAlib.LowRank.Gaussian.Certification.lateGNAlgorithm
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
        count: $1$
        guarantee: The two directions share one non-adaptive batch.
      - name: Forward products
        count: $\ell$
        guarantee: One product per column submitted to $\mathbf{A}$.
      - name: Adjoint products
        count: $p$
        guarantee: One product per column submitted to $\mathbf{A}^{\mathsf{T}}$.
      - name: Gaussian draws
        count: $n\ell+mp$
        guarantee: The sampling charge is $w(n\ell+mp)$. No matrix pass is needed.
      - name: Local arithmetic
        count: $\mathsf{F}+\mathsf{C}$
        guarantee: Upper bound under the stated kernel prices.
    space:
      storage:
      - name: Output entries
        count: $(m+n)h$
        details: Both factors share one buffer.
      - name: Peak scratch entries
        count: $n\ell+mp+(m+n)b+\max(\mathsf{J},\mathsf{L})$
        details: Includes the sampled blocks and work buffers of the deterministic solve.
      memory_notes: The sampled blocks occupy $n\ell+mp$ scratch entries throughout the solve. The shared factor routine
        needs $\mathsf{P}=mb+2ab+(2a+2b+1)t$ scratch entries, including the guarded inverse. The initial stage needs
        $\mathsf{J}=m\ell+np+\mathsf{P}$. Compression needs $\mathsf{L}=(2m+2b+n+1)u+(u+n+1)v+uh$. Both stages share
        scratch beyond the temporary pair of factors. The peak counts explicitly allocated real entries. The returned
        pair and private workspace inside primitive calls are excluded. If a dense matrix is needed, [multiply the packed
        factors](/explore/library/declarations/NLAlib.LowRank.Oracle.materializeFactors/) separately. This costs $2mnh$
        additional operations and $mn$ output entries, with no further queries.
    evidence:
      cost_sources:
      - decl:NLAlib.LowRank.Gaussian.lateGNFactors_budget
      - decl:NLAlib.LowRank.Gaussian.budgetCost_prices
      - decl:NLAlib.LowRank.Gaussian.Budget.exec
      - decl:NLAlib.LowRank.Gaussian.price
      - decl:NLAlib.LowRank.Gaussian.two_budget
      - decl:NLAlib.LowRank.Oracle.lateGNFactors_oracleCost
      - decl:NLAlib.LowRank.Oracle.lateGNFactors_resources
      - decl:NLAlib.SpectralKernels.arithmeticPrice
      - decl:NLAlib.LowRank.Oracle.factor_resources
      - decl:NLAlib.SpectralKernels.pseudoinverse_resources
      - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
      - decl:NLAlib.Ops.exec_within
      - decl:NLAlib.LowRank.Oracle.generalizedNystromFactors_resources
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
        Let $\mathbf{B}=\mathbf{A}\mathbf{X}(\mathbf{P}^{\mathsf{T}} \mathbf{A}\mathbf{X})^\dagger \mathbf{P}^{\mathsf{T}} \mathbf{A}$. The run returns factors whose product $\mathbf{U}\mathbf{V}^{\mathsf{T}}$ minimizes $\|\mathbf{B}-\mathbf{D}\|_{\mathsf{F}}$ over $\operatorname{rank}(\mathbf{D})\le k$. At a tie the compressed SVD can select a different minimizer from a full SVD. The cursor advances by $n\ell+mp$ positions. Cells outside the output block are preserved.

        **Gaussian error bound.** For $\ell\ge k+2$ and $p\ge\ell+2$, put $g(a,b)=1+a/(b-a-1)$. The expected squared Frobenius error is at most $2+8g(\ell,p)g(k,\ell)$ times the optimal squared rank-$k$ error. This perturbation estimate allows a measurable choice of minimizer.

        **Necessary width.** Suppose the squared Frobenius error is within a factor $1+\varepsilon$ of optimal with probability at least $1/2$ for every real symmetric input of order $k+3\lfloor k/(8\varepsilon)\rfloor$. For $0<\varepsilon\le\min(1/6500,k/14000)$, the first sketch must have $\ell>k/(12800\varepsilon)$ columns. This hypothesis includes indefinite inputs.
      finite_execution:
        source: decl:NLAlib.LowRank.Gaussian.Certification.lateGN_checked
        statement: The checked program terminates with the stated output under its model contracts. For a finite backend,
          size admission, legal initial words, the primitive contracts and sufficient payload and instruction limits
          give the same guarantee. The program budget includes control and workspace at the supplied prices.
      sources:
      - decl:NLAlib.LowRank.Gaussian.lateGNFactors_gaussian
      - decl:NLAlib.LowRank.Gaussian.integral_frobNorm_sub_lateGNFactors_sq_le
      - decl:NLAlib.LowRank.Gaussian.natCast_div_lt_of_lateGNFactors
      - decl:NLAlib.LowRank.Gaussian.lateGNFactors_writes
      - decl:NLAlib.LowRank.Gaussian.hasLaw_block
      - decl:NLAlib.LowRank.Gaussian.indepFun_blocks
      - decl:NLAlib.LowRank.Gaussian.best_result_of_writes
      - decl:NLAlib.Ops.sampleVector_writes
      - decl:NLAlib.LowRank.Oracle.lateGNFactors_writes
      - decl:NLAlib.LowRank.Oracle.Factored
      - decl:NLAlib.LowRank.Oracle.factor_writes
      - decl:NLAlib.SpectralKernels.pseudoinverse_writes
      - decl:NLAlib.SpectralKernels.exactLocal_of_contracts
      - decl:NLAlib.Ops.RealKernels.Family.isBatchedOracle
      - decl:NLAlib.LowRank.Oracle.generalizedNystromFactors_writes
      - decl:NLAlib.LowRank.Oracle.compress_writes
      - decl:NLAlib.LowRank.Oracle.best_lift
      - decl:NLAlib.LowRank.Oracle.BestFactors
::: end-implementation

{{ generated:implementation-source }}
