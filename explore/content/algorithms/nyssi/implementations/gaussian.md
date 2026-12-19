---
uid: 0e552659-18b7-5104-9e09-05b0ca35e303
kind: implementation
id: gaussian
algorithm: nyssi
title: Nyström subspace iteration · Gaussian tape
summary: Draw the starting block before the first query. Return two low-rank factors.
status: ready
order: 0
requires_certificate: NLAlib.LowRank.Gaussian.nystromSIFactors_gaussian
implementation_declarations:
- NLAlib.LowRank.Gaussian.nystromSIFactors
- NLAlib.LowRank.Gaussian.one
- NLAlib.LowRank.Gaussian.drawBlock
- NLAlib.Ops.sampleVector
- NLAlib.LowRank.Gaussian.includeCore
- NLAlib.LowRank.Oracle.nystromSIFactors
- NLAlib.LowRank.Oracle.nystromFactors
- NLAlib.LowRank.Oracle.factor
- NLAlib.SpectralKernels.pseudoinverse
- NLAlib.SpectralKernels.transpose
arithmetic_models:
- id: exact
  analyses: [nyssi/bounds]
  signature_routine: NLAlib.LowRank.Gaussian.nystromSIFactors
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
    type: Number of power steps, $q\ge 0$ an integer
  - name: $\tau$
    type: Random tape with an independent standard Gaussian stream
  output:
  - name: $\mathbf{U}$
    type: Left factor in $\mathbb{R}^{m\times b}$ at offset zero
  - name: $\mathbf{V}^{\mathsf{T}}$
    type: Transposed right factor in $\mathbb{R}^{b\times n}$ at offset $mb$
  algorithm: |-
    **Sample the start.** Fill $\mathbf{X}\in\mathbb{R}^{n\times\ell}$ column by column with the next $n\ell$ Gaussian draws.

    Set $m=n$. Use $a=b=\ell$.

    1. Copy $\mathbf{X}$ into $\mathbf{P}$. Repeat $q$ times, replacing $\mathbf{P}$ by the answer to $\mathbf{H}\mathbf{P}$.
    2. Retain $\mathbf{P}=\mathbf{H}^q\mathbf{X}$ and query $\mathbf{Y}=\mathbf{H}\mathbf{P}$. Set $\mathbf{Z}=\mathbf{Y}$.

    The final query supplies $\mathbf{H}^{q+1}\mathbf{X}$. Only the last two powers enter the cross product. At $q=0$ the only query is $\mathbf{H}\mathbf{X}$.

    **Form the factors.** Compute $\mathbf{G}=\mathbf{P}^{\mathsf{T}} \mathbf{Y}$ and use its thin SVD to invert only nonzero singular values. Set
    $$
    \mathbf{L}=\mathbf{Y}\mathbf{G}^\dagger,\qquad \mathbf{R}=\mathbf{Z}^{\mathsf{T}}.
    $$ Return $\mathbf{U}=\mathbf{L}$ and $\mathbf{V}^{\mathsf{T}}=\mathbf{R}$ in consecutive column-major blocks.
  algorithm_sources:
  - decl:NLAlib.LowRank.Gaussian.nystromSIFactors
  - decl:NLAlib.LowRank.Gaussian.one
  - decl:NLAlib.LowRank.Gaussian.drawBlock
  - decl:NLAlib.Ops.sampleVector
  - decl:NLAlib.LowRank.Gaussian.includeCore
  - decl:NLAlib.LowRank.Oracle.nystromSIFactors
  - decl:NLAlib.LowRank.Oracle.nystromFactors
  - decl:NLAlib.LowRank.Oracle.factor
  - decl:NLAlib.SpectralKernels.pseudoinverse
  - decl:NLAlib.SpectralKernels.transpose
  - decl:NLAlib.Ops.RealKernels.denseSpectralOracle
models:
  exact:
    contract:
      model_note: Only batched queries can read $\mathbf{H}$. The routine samples its own start. The execution guarantee
        holds for every tape. Local operations use exact real scalars, zero tests, dense products and thin SVD on stored
        matrices.
      certified_model:
        profile: dense-spectral-batched-sampled
        algorithm: NLAlib.LowRank.Gaussian.Certification.nystromSIAlgorithm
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
      operations:
      - name: Passes
        count: $q+1$
        guarantee: The $q$ power steps precede one final forward batch.
      - name: Forward products
        count: $(q+1)\ell$
        guarantee: One product per column submitted to $\mathbf{H}$.
      - name: Adjoint products
        count: $0$
        guarantee: Symmetry lets the forward answers serve as adjoint images.
      - name: Gaussian draws
        count: $n\ell$
        guarantee: The sampling charge is $w(n\ell)$. No matrix pass is needed.
      - name: Local arithmetic
        count: $\mathsf{F}$
        guarantee: Upper bound under the stated kernel prices.
    space:
      storage:
      - name: Output entries
        count: $(m+n)b$
        details: Both factors share one buffer.
      - name: Peak scratch entries
        count: $n\ell+2n\ell+\mathsf{P}$
        details: Includes the sampled blocks and work buffers of the deterministic solve.
      memory_notes: The sampled blocks occupy $n\ell$ scratch entries throughout the solve. The shared factor routine
        needs $\mathsf{P}=mb+2ab+(2a+2b+1)t$ scratch entries, including the guarded inverse. The peak counts explicitly
        allocated real entries. The returned pair and private workspace inside primitive calls are excluded. If a dense
        matrix is needed, [multiply the packed factors](/explore/library/declarations/NLAlib.LowRank.Oracle.materializeFactors/)
        separately. This costs $2mnb$ additional operations and $mn$ output entries, with no further queries.
    evidence:
      cost_sources:
      - decl:NLAlib.LowRank.Gaussian.nystromSIFactors_budget
      - decl:NLAlib.LowRank.Gaussian.budgetCost_prices
      - decl:NLAlib.LowRank.Gaussian.Budget.exec
      - decl:NLAlib.LowRank.Gaussian.price
      - decl:NLAlib.LowRank.Gaussian.one_budget
      - decl:NLAlib.LowRank.Oracle.nystromSIFactors_oracleCost
      - decl:NLAlib.LowRank.Oracle.nystromSIFactors_resources
      - decl:NLAlib.SpectralKernels.arithmeticPrice
      - decl:NLAlib.LowRank.Oracle.factor_resources
      - decl:NLAlib.SpectralKernels.pseudoinverse_resources
      - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
      - decl:NLAlib.Ops.exec_within
      - decl:NLAlib.LowRank.Oracle.materializeFactors_resources
      - decl:NLAlib.LowRank.Oracle.materializeFactors_oracleCost
      - decl:NLAlib.LowRank.Oracle.materializeFactors_writes
    result:
      assumptions: Assume exact local kernels and exact batch responses for the same hidden matrix. Provide an output
        buffer of at least $(m+n)b$ real entries. The starting blocks may be rank deficient. Fix the oracle, initial
        memory and cursor independently of the draws. The distributional statement assumes independent standard normal
        entries on the Gaussian stream.
      accuracy: |-
        Take $\mathbf{D}=\mathbf{H}^q\mathbf{X}$. The run succeeds and returns $\mathbf{U}\mathbf{V}^{\mathsf{T}}=\mathbf{H}\mathbf{D}(\mathbf{D}^{\mathsf{T}} \mathbf{H}\mathbf{D})^\dagger \mathbf{D}^{\mathsf{T}} \mathbf{H}$. The cursor advances by $n\ell$ positions. Cells outside the output block are preserved.

        **Gaussian error bound.** For positive semidefinite $\mathbf{H}$, $\ell\ge k+2$, $\eta>0$, write $E=(1+\eta)^2\sigma_{k+1}(\mathbf{H})+c\frac{k}{\ell-k-1}\|\mathbf{H}-[\mathbf{H}]_k\|_*$ with $c=\exp(-8q\eta/(2+\eta))$. The expected spectral error is at most $E$. Singular values here start at index one.
      finite_execution:
        source: decl:NLAlib.LowRank.Gaussian.Certification.nystromSI_checked
        statement: The checked program terminates with the stated output under its model contracts. For a finite backend,
          size admission, legal initial words, the primitive contracts and sufficient payload and instruction limits
          give the same guarantee. The program budget includes control and workspace at the supplied prices.
      sources:
      - decl:NLAlib.LowRank.Gaussian.nystromSIFactors_gaussian
      - decl:NLAlib.LowRank.Gaussian.integral_specNorm_sub_nystromSIFactors_le
      - decl:NLAlib.LowRank.Gaussian.nystromSIFactors_writes
      - decl:NLAlib.LowRank.Gaussian.hasLaw_block
      - decl:NLAlib.LowRank.Gaussian.result_of_writes
      - decl:NLAlib.Ops.sampleVector_writes
      - decl:NLAlib.LowRank.Oracle.nystromSIFactors_writes
      - decl:NLAlib.LowRank.Oracle.Factored
      - decl:NLAlib.LowRank.Oracle.factor_writes
      - decl:NLAlib.SpectralKernels.pseudoinverse_writes
      - decl:NLAlib.SpectralKernels.exactLocal_of_contracts
      - decl:NLAlib.Ops.RealKernels.Family.isBatchedOracle
::: end-implementation

{{ generated:implementation-source }}
