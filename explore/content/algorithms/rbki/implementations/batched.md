---
uid: 27687175-2881-4a04-a90d-c48b0ca71143
kind: implementation
id: batched
algorithm: rbki
title: Randomized block Krylov in low-rank factors
summary: Return the two factors directly from the sketches.
status: ready
order: 1
requires_certificate: NLAlib.LowRank.Oracle.rbkiFactors_resources
implementation_declarations:
- NLAlib.LowRank.Oracle.rbkiFactors
- NLAlib.LowRank.Oracle.rbkiSumFactors
- NLAlib.LowRank.Oracle.factor
- NLAlib.SpectralKernels.pseudoinverse
- NLAlib.SpectralKernels.transpose
arithmetic_models:
- id: exact
  analyses: [rbki/bounds]
  signature_routine: NLAlib.LowRank.Oracle.rbkiFactors
  title: Exact real arithmetic with batched matrix access
  guarantees: A forward batch returns $\mathbf{A}\mathbf{D}$ for the submitted block $\mathbf{D}$. An adjoint batch returns $\mathbf{A}^{\mathsf{T}} \mathbf{D}$. In a joint batch both inputs are fixed before either answer is available. Dense products and thin singular value decompositions are exact. Division is used only for nonzero singular values.
---

::: implementation
schema: implementation/v1
id: batched-factors
label: Main theorem
title: Exact factor product
procedure:
  input:
  - name: $\mathbf{A}$
    type: Hidden real matrix of size $m\times n$
  - name: $\mathbf{X}$
    type: Stored starting block in $\mathbb{R}^{n\times\ell}$
  - name: $q$
    type: Number of Krylov blocks, $q\ge 0$ an integer
  output:
  - name: $\mathbf{U}$
    type: Left factor in $\mathbb{R}^{m\times b}$ at offset zero
  - name: $\mathbf{V}^{\mathsf{T}}$
    type: Transposed right factor in $\mathbb{R}^{b\times n}$ at offset $mb$
  algorithm: |-
    Use $a=b=q\ell$.

    1. Start with $\mathbf{D}_0=\mathbf{X}$.
    2. For $j=0,\ldots,q-1$, query $\mathbf{Y}_j=\mathbf{A}\mathbf{D}_j$, then $\mathbf{D}_{j+1}=\mathbf{A}^{\mathsf{T}} \mathbf{Y}_j$.
    3. Concatenate $\mathbf{Y}=[\mathbf{Y}_0,\ldots,\mathbf{Y}_{q-1}]$ and $\mathbf{Z}=[\mathbf{D}_1,\ldots,\mathbf{D}_q]$. Set $\mathbf{P}=\mathbf{Y}$.

    The adjoint answers already supply $\mathbf{A}^{\mathsf{T}} \mathbf{Y}$. This is the two-space routine with the second start empty and all $q$ levels assigned to $\mathbf{X}$. At $q=0$ both sketches have zero columns.

    **Form the factors.** Compute $\mathbf{G}=\mathbf{P}^{\mathsf{T}} \mathbf{Y}$ and use its thin SVD to invert only nonzero singular values. Set
    $$
    \mathbf{L}=\mathbf{Y}\mathbf{G}^\dagger,\qquad \mathbf{R}=\mathbf{Z}^{\mathsf{T}}.
    $$ Return $\mathbf{U}=\mathbf{L}$ and $\mathbf{V}^{\mathsf{T}}=\mathbf{R}$ in consecutive column-major blocks.
  algorithm_sources:
  - decl:NLAlib.LowRank.Oracle.rbkiFactors
  - decl:NLAlib.LowRank.Oracle.rbkiSumFactors
  - decl:NLAlib.LowRank.Oracle.factor
  - decl:NLAlib.SpectralKernels.pseudoinverse
  - decl:NLAlib.SpectralKernels.transpose
  - decl:NLAlib.Ops.RealKernels.denseSpectralOracle
models:
  exact:
    contract:
      model_note: Only batched queries can read $\mathbf{A}$. The caller supplies the starting blocks in column-major
        order, including any random draws. Local operations use exact real scalars, zero tests, dense products and thin
        SVD on stored matrices.
      certified_model:
        profile: dense-spectral-batched
        algorithm: NLAlib.LowRank.Oracle.Certification.rbkiAlgorithm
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
      operations:
      - name: Passes
        count: $2q$
        guarantee: Each of the $q$ levels uses a forward batch and a dependent adjoint batch.
      - name: Forward products
        count: $q\ell$
        guarantee: One product per column submitted to $\mathbf{A}$.
      - name: Adjoint products
        count: $q\ell$
        guarantee: One product per column submitted to $\mathbf{A}^{\mathsf{T}}$.
      - name: Local arithmetic
        count: $\mathsf{F}$
        guarantee: Upper bound under the stated kernel prices.
    space:
      storage:
      - name: Output entries
        count: $(m+n)b$
        details: Both factors share one buffer.
      - name: Peak scratch entries
        count: $n(\ell+b)+mb+\mathsf{P}$
        details: Additional storage for the routine.
      memory_notes: The shared factor routine needs $\mathsf{P}=mb+2ab+(2a+2b+1)t$ scratch entries, including the guarded
        inverse. The peak counts explicitly allocated real entries. Input buffers, the returned pair and private workspace
        inside primitive calls are excluded. If a dense matrix is needed, [multiply the packed factors](/explore/library/declarations/NLAlib.LowRank.Oracle.materializeFactors/)
        separately. This costs $2mnb$ additional operations and $mn$ output entries, with no further queries.
    evidence:
      cost_sources:
      - decl:NLAlib.LowRank.Oracle.rbkiFactors_oracleCost
      - decl:NLAlib.LowRank.Oracle.rbkiFactors_resources
      - decl:NLAlib.SpectralKernels.arithmeticPrice
      - decl:NLAlib.LowRank.Oracle.factor_resources
      - decl:NLAlib.SpectralKernels.pseudoinverse_resources
      - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
      - decl:NLAlib.Ops.exec_within
      - decl:NLAlib.LowRank.Oracle.materializeFactors_resources
      - decl:NLAlib.LowRank.Oracle.materializeFactors_oracleCost
      - decl:NLAlib.LowRank.Oracle.materializeFactors_writes
    result:
      assumptions: Assume exact local kernels and exact batch responses for the same hidden matrix. Supply the stated
        inputs in live buffers and a separate output buffer of at least $(m+n)b$ real entries. The starting blocks may
        be rank deficient.
      accuracy: Write $\mathbf{P}_{\mathbf{D}}$ for the orthogonal projector onto the column space of $\mathbf{D}$. Let
        $\mathbf{K}_s(\mathbf{M},\mathbf{D})=[\mathbf{D},\mathbf{M}\mathbf{D},\ldots,\mathbf{M}^{s-1}\mathbf{D}]$ with
        zero columns at $s=0$. The run succeeds and returns $\mathbf{U}\mathbf{V}^{\mathsf{T}}=\mathbf{P}_{\mathbf{A}
        \mathbf{K}_q(\mathbf{A}^{\mathsf{T}} \mathbf{A},\mathbf{X})} \mathbf{A}$. The tape position and all cells outside
        the output block are unchanged.
      finite_execution:
        source: decl:NLAlib.LowRank.Oracle.Certification.rbki_checked
        statement: The checked program terminates with the stated output under its model contracts. For a finite backend,
          size admission, legal initial words, the primitive contracts and sufficient payload and instruction limits
          give the same guarantee. The program budget includes control and workspace at the supplied prices.
      sources:
      - decl:NLAlib.LowRank.Oracle.rbkiFactors_writes
      - decl:NLAlib.LowRank.Oracle.Factored
      - decl:NLAlib.LowRank.Oracle.factor_writes
      - decl:NLAlib.SpectralKernels.pseudoinverse_writes
      - decl:NLAlib.SpectralKernels.exactLocal_of_contracts
      - decl:NLAlib.Ops.RealKernels.Family.isBatchedOracle
::: end-implementation

{{ generated:implementation-source }}
