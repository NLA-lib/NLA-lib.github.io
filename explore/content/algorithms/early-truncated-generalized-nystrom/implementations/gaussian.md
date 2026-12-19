---
uid: e039b51c-f422-5d42-8411-287ad086b538
kind: implementation
id: gaussian
algorithm: early-truncated-generalized-nystrom
title: Generalized Nyström with early truncation · Gaussian tape
summary: Draw two independent sketches before the first query. Return two low-rank factors.
status: ready
order: 0
requires_certificate: NLAlib.LowRank.Gaussian.earlyGNFactors_gaussian
implementation_declarations:
- NLAlib.LowRank.Gaussian.earlyGNFactors
- NLAlib.LowRank.Gaussian.two
- NLAlib.LowRank.Gaussian.drawBlock
- NLAlib.Ops.sampleVector
- NLAlib.LowRank.Gaussian.includeCore
- NLAlib.LowRank.Oracle.earlyGNFactors
- NLAlib.SpectralKernels.truncate
- NLAlib.LowRank.batchedGeneralizedNystrom
- NLAlib.LowRank.Oracle.factor
- NLAlib.SpectralKernels.pseudoinverse
- NLAlib.SpectralKernels.transpose
arithmetic_models:
- id: exact
  analyses: [early-truncated-generalized-nystrom/bounds]
  signature_routine: NLAlib.LowRank.Gaussian.earlyGNFactors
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
    type: Left factor in $\mathbb{R}^{m\times b}$ at offset zero
  - name: $\mathbf{V}^{\mathsf{T}}$
    type: Transposed right factor in $\mathbb{R}^{b\times n}$ at offset $mb$
  algorithm: |-
    **Sample the start.** Fill $\mathbf{X}\in\mathbb{R}^{n\times\ell}$ column by column with the next $n\ell$ Gaussian draws. Use the next $mp$ positions for $\mathbf{P}\in\mathbb{R}^{m\times p}$. Disjoint windows give independent sketches under the tape law.

    Use $a=\ell$ and $b=p$.

    Fix $\mathbf{X}$ and $\mathbf{P}$ before reading either answer. Submit them in one joint batch to obtain $\mathbf{Y}=\mathbf{A}\mathbf{X}$ and $\mathbf{Z}=\mathbf{A}^{\mathsf{T}} \mathbf{P}$. The cross product $\mathbf{P}^{\mathsf{T}} \mathbf{Y}$ has size $p\times\ell$, so the two sketch widths can differ. Replace $\mathbf{Y}$ by $[\mathbf{Y}]_k$ using its thin SVD. Keep $\mathbf{P}$ and $\mathbf{Z}$ unchanged.

    **Form the factors.** Compute $\mathbf{G}=\mathbf{P}^{\mathsf{T}} \mathbf{Y}$ and use its thin SVD to invert only nonzero singular values. Set
    $$
    \mathbf{L}=\mathbf{Y}\mathbf{G}^\dagger,\qquad \mathbf{R}=\mathbf{Z}^{\mathsf{T}}.
    $$ Return $\mathbf{U}=\mathbf{L}$ and $\mathbf{V}^{\mathsf{T}}=\mathbf{R}$ in consecutive column-major blocks.
  algorithm_sources:
  - decl:NLAlib.LowRank.Gaussian.earlyGNFactors
  - decl:NLAlib.LowRank.Gaussian.two
  - decl:NLAlib.LowRank.Gaussian.drawBlock
  - decl:NLAlib.Ops.sampleVector
  - decl:NLAlib.LowRank.Gaussian.includeCore
  - decl:NLAlib.LowRank.Oracle.earlyGNFactors
  - decl:NLAlib.SpectralKernels.truncate
  - decl:NLAlib.LowRank.batchedGeneralizedNystrom
  - decl:NLAlib.LowRank.Oracle.factor
  - decl:NLAlib.SpectralKernels.pseudoinverse
  - decl:NLAlib.SpectralKernels.transpose
  - decl:NLAlib.Ops.RealKernels.denseSpectralOracle
models:
  exact:
    contract:
      model_note: Only batched queries can read $\mathbf{A}$. The routine samples its own start. The execution guarantee
        holds for every tape. Local operations use exact real scalars, zero tests, dense products and thin SVD on stored
        matrices.
      certified_model:
        profile: dense-spectral-batched-sampled
        algorithm: NLAlib.LowRank.Gaussian.Certification.earlyGNAlgorithm
      operation_guarantees: |-
        For local arithmetic, charge $2xyz$ for an $x\times y$ by $y\times z$ product and $\mathsf{S}(x,y)$ for the supplied cost of a thin SVD. Each scalar multiply or divide costs one. Copies, tests, constants and oracle calls contribute zero to this arithmetic total.

        One Gaussian tape read costs $w$ units. The sampling charge is separate from local arithmetic and matrix products.
    work:
      cost: |-
        For the $b\times a$ cross sketch, put $t=\min(a,b)$. The local work bound for forming the factors is
        $$
        \mathsf{F}=4mab+\mathsf{S}(b,a)+at+2atb.
        $$
        The term $at$ bounds the guarded divisions. Early truncation scales $h_0=\min(k,m,\ell)$ columns and reconstructs only the sketch.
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
        count: $\mathsf{S}(m,\ell)+mh_0+2mh_0\ell+\mathsf{F}$
        guarantee: Upper bound under the stated kernel prices.
    space:
      storage:
      - name: Output entries
        count: $(m+n)b$
        details: Both factors share one buffer.
      - name: Peak scratch entries
        count: $n\ell+mp+2m\ell+np+\max(\mathsf{P},\mathsf{T})$
        details: Includes the sampled blocks and work buffers of the deterministic solve.
      memory_notes: The sampled blocks occupy $n\ell+mp$ scratch entries throughout the solve. The shared factor routine
        needs $\mathsf{P}=mb+2ab+(2a+2b+1)t$ scratch entries, including the guarded inverse. With $g=\min(m,\ell)$ the
        sketch truncation needs $\mathsf{T}=(m+\ell+1)g+(m+\ell)h_0$. The peak counts explicitly allocated real entries.
        The returned pair and private workspace inside primitive calls are excluded. If a dense matrix is needed, [multiply
        the packed factors](/explore/library/declarations/NLAlib.LowRank.Oracle.materializeFactors/) separately. This
        costs $2mnb$ additional operations and $mn$ output entries, with no further queries.
    evidence:
      cost_sources:
      - decl:NLAlib.LowRank.Gaussian.earlyGNFactors_budget
      - decl:NLAlib.LowRank.Gaussian.budgetCost_prices
      - decl:NLAlib.LowRank.Gaussian.Budget.exec
      - decl:NLAlib.LowRank.Gaussian.price
      - decl:NLAlib.LowRank.Gaussian.two_budget
      - decl:NLAlib.LowRank.Oracle.earlyGNFactors_oracleCost
      - decl:NLAlib.LowRank.Oracle.earlyGNFactors_resources
      - decl:NLAlib.SpectralKernels.arithmeticPrice
      - decl:NLAlib.LowRank.Oracle.factor_resources
      - decl:NLAlib.SpectralKernels.pseudoinverse_resources
      - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
      - decl:NLAlib.Ops.exec_within
      - decl:NLAlib.LowRank.Oracle.truncate_resources
      - decl:NLAlib.LowRank.Oracle.materializeFactors_resources
      - decl:NLAlib.LowRank.Oracle.materializeFactors_oracleCost
      - decl:NLAlib.LowRank.Oracle.materializeFactors_writes
    result:
      assumptions: Assume exact local kernels and exact batch responses for the same hidden matrix. Provide an output
        buffer of at least $(m+n)b$ real entries. The starting blocks may be rank deficient. Fix the oracle, initial
        memory and cursor independently of the draws. The distributional statement assumes independent standard normal
        entries on the Gaussian stream.
      accuracy: |-
        The run succeeds and returns $\mathbf{U}\mathbf{V}^{\mathsf{T}}=[\mathbf{A}\mathbf{X}]_k(\mathbf{P}^{\mathsf{T}} [\mathbf{A}\mathbf{X}]_k)^\dagger \mathbf{P}^{\mathsf{T}} \mathbf{A}$. The cursor advances by $n\ell+mp$ positions. Cells outside the output block are preserved.

        **Gaussian error bound.** For $0<\varepsilon\le1$ and the sufficient range and co-range widths in the theorem, the expected squared Frobenius error is at most $1+\varepsilon$ times the optimal squared error at rank $k$.
      finite_execution:
        source: decl:NLAlib.LowRank.Gaussian.Certification.earlyGN_checked
        statement: The checked program terminates with the stated output under its model contracts. For a finite backend,
          size admission, legal initial words, the primitive contracts and sufficient payload and instruction limits
          give the same guarantee. The program budget includes control and workspace at the supplied prices.
      sources:
      - decl:NLAlib.LowRank.Gaussian.earlyGNFactors_gaussian
      - decl:NLAlib.LowRank.Gaussian.earlyGNFactors_writes
      - decl:NLAlib.LowRank.Gaussian.hasLaw_block
      - decl:NLAlib.LowRank.Gaussian.indepFun_blocks
      - decl:NLAlib.LowRank.Gaussian.result_of_writes
      - decl:NLAlib.Ops.sampleVector_writes
      - decl:NLAlib.LowRank.Gaussian.integral_frobNorm_sub_earlyGNFactors_sq_le
      - decl:NLAlib.LowRank.Oracle.earlyGNFactors_writes
      - decl:NLAlib.LowRank.Oracle.Factored
      - decl:NLAlib.LowRank.Oracle.factor_writes
      - decl:NLAlib.SpectralKernels.pseudoinverse_writes
      - decl:NLAlib.SpectralKernels.exactLocal_of_contracts
      - decl:NLAlib.Ops.RealKernels.Family.isBatchedOracle
      - decl:NLAlib.SpectralKernels.truncate_writes
::: end-implementation

{{ generated:implementation-source }}
