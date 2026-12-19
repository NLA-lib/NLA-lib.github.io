---
uid: 47f2edd8-f71a-55b8-9383-6f705f4eeac3
kind: implementation
id: full-reorthogonalization
algorithm: golub-kahan
title: Block Golub–Kahan with full reorthogonalization
summary: One fixed program that draws the start block, applies the two products, and extends each basis against all of its stored blocks through an abstract extension operation.
status: ready
order: 1
implementation_declarations:
- NLAlib.Krylov.GolubKahan.Band.solveRoutine
- NLAlib.Krylov.GolubKahan.Band.solve
- NLAlib.Krylov.GolubKahan.Band.step
- NLAlib.Krylov.GolubKahan.Band.applyColumns
- NLAlib.Krylov.GolubKahan.Band.linkedSolveRoutine
- NLAlib.Krylov.GolubKahan.Band.linkTable
arithmetic_models:
- id: exact
  analyses: [golub-kahan/exact]
  custom_model: true
  guarantees: >-
    The two product maps return the exact forward and adjoint actions. Basis extension meets the exact extension contract. Each draw copies the next tape word.
  arithmetic: exact
- id: rounded
  custom_model: true
  guarantees: >-
    The forward and adjoint products have error at most $\delta\|\mathbf v\|_2$ and $\delta^\prime\|\mathbf v\|_2$, respectively. Basis extension meets its rounded contract at the admitted dimensions, with parameters $(\eta_0,\mu,\varepsilon)$. Each draw copies the next tape word.
  title: Rounded extension and products
library_algorithm: block-golub-kahan
library_results: false
result_ids:
- block-golub-kahan-orthogonality
- block-golub-kahan-residual
- block-golub-kahan-forward-error
- basis-extension-gram-defect
- gram-defect-projector-distance
search_aliases:
- block Golub–Kahan driver
- abstract basis extension
source_guides:
- docs/algorithms/Block-Golub-Kahan.md
---

This page describes the library's program for the block Golub–Kahan process. The driver performs no arithmetic of its own: it draws the start block from a tape, applies $\mathbf{A}$ and its adjoint column by column, and calls an extension operation for every orthogonalization. Full reorthogonalization means that every extension is against all stored columns of its side. The matrix is real and is reached only through the two products. The block width is written $\ell$; the Lean statements name it `b`.

The exact certificate identifies the stored output with an exact process. The rounded execution theorems connect the stored output to a rounded-run relation; separate theorems then bound the decoded bases and factors. Generic linking theorems establish both connections when the abstract extension is replaced by a program satisfying its corresponding contract. The scope section records what further specialization is still needed.

::: implementation
schema: implementation/v1
id: block-golub-kahan-output
label: Main theorem
title: Block Golub–Kahan stored factors
procedure:
  input:
  - name: $\mathbf A$
    type: Real $m\times n$ matrix supplied by forward and adjoint oracles
  - name: $\ell,q$
    type: Block width and number of steps
  - name: $\boldsymbol\Omega$
    type: $n\times\ell$ start block drawn from the tape
  output:
  - name: $\mathbf U$
    type: Stored left basis with $q\ell$ columns of length $m$
  - name: $\mathbf V$
    type: Stored right basis with $(q+1)\ell$ columns of length $n$
  - name: $\mathbf G$
    type: Initial $\ell\times\ell$ right-basis extension coefficients
  - name: $\mathbf R$
    type: Packed coefficients from the subsequent left-basis extensions
  - name: $\mathbf S$
    type: Packed coefficients from the subsequent right-basis extensions
  algorithm: |-
    1. Draw $n\ell$ scalar words to fill the start block $\boldsymbol\Omega$.
    2. Extend the empty right basis by $\boldsymbol\Omega$, storing its basis and initial coefficient block $\mathbf G$.
    3. For $j=0,\ldots,q-1$:
       1. Apply $\mathbf A$ to each of the $\ell$ columns of the current right block.
       2. Extend the full stored left basis by the resulting block, saving its extension coefficients in $\mathbf R$.
       3. Apply $\mathbf A^{\mathsf T}$ to each column of the new left block.
       4. Extend the full stored right basis by that block, saving its coefficients in $\mathbf S$.
    4. Return all five arrays and release the work block.
  algorithm_sources:
  - decl:NLAlib.Krylov.GolubKahan.Band.solve
  - decl:NLAlib.Krylov.GolubKahan.Band.step
work:
  cost: Counts are for the abstract driver. Extension is one primitive call with model-supplied work and workspace, not
    a unit-cost arithmetic operation. The two product contributions are $q\ell T_f(m,n)$ and $q\ell T_a(n,m)$ ops. Full
    work and span additionally charge structural instructions.
  operations:
  - name: Tape draw
    primitive: tape-draw
    count: $n\ell$
    guarantee: Copies the next scalar word from the tape. A tape alone does not assert a Gaussian law.
  - name: Forward product
    primitive: matvec
    work_per_call: $T_f(m,n)$ ops
    oracle: forward matvecs
    count: $q\ell$
    guarantee: Returns one forward product satisfying the selected error contract.
  - name: Adjoint product
    primitive: adjoint-product
    work_per_call: $T_a(n,m)$ ops
    oracle: adjoint matvecs
    count: $q\ell$
    guarantee: Returns one transpose product satisfying the selected error contract.
  - name: Basis extension
    primitive: basis-extension
    count: $2q+1$
    guarantee: Extends against all stored columns, using the exact or rounded extension contract. Its work and workspace
      depend on both row count and current basis width.
  other_work:
    count: $2q+1$ basis extensions + $n\ell$ tape reads + structural work
    guarantee: Each extension is priced at its current basis dimensions. The model supplies the structural instruction
      weights.
space:
  storage:
  - name: Abstract cell
    count: $q\ell m+(q+1)\ell n+\ell^2+\ell^2q(q+1)/2+\ell^2q(q+3)/2+S$
    details: The supplied payload is the sum of the five packed output capacities. $w$ is the largest declared workspace
      among all draws, products and extensions at their actual dimensions; $w_{\mathrm q}$ is the query reservation (zero
      when there are no queries). The matrix is external oracle data. The dense packed coefficient allocation does not
      shrink merely because the mathematical relations are banded.
    parts:
    - name: Supplied storage
      count: $q\ell m+(q+1)\ell n+\ell^2+\ell^2q(q+1)/2+\ell^2q(q+3)/2$
    - name: Scratch
      count: $S=\max(m,n)\ell+w+w_{\mathrm q}$
result:
  assumptions: Supply five live output buffers with distinct indices and sufficient capacity. Rank loss is represented
    by zero basis columns. Product and basis-extension contracts are those of the selected model.
models:
  exact:
    contract:
      model_note: The products use [exact forward and adjoint access](/explore/operation-models/forward-adjoint-oracle/#exact-adjoint-access).
        Basis extension and tape reads have separate contracts.
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.GolubKahan.Band.Certification.original_staticBudget
      - decl:NLAlib.Krylov.GolubKahan.Band.Certification.staticPeak_solveProgram_le_solvePeak
    result:
      assumptions: Assume exact forward and adjoint products, exact basis extension, and the tape-draw contract.
      accuracy: 'The same run consumes exactly $n\ell$ tape words and writes an exact block Golub–Kahan stored history.
        Its returned factor product equals the untruncated block Krylov approximation: $$\mathbf U\mathbf S^{\mathsf
        T}\mathbf V^{\mathsf T}=\mathsf{rbki}(\mathbf A,\boldsymbol\Omega,q).$$ Gaussian approximation bounds apply only
        under their separate distributional hypotheses on the start block.'
      sources:
      - decl:NLAlib.Krylov.GolubKahan.Band.Certification.certifies
      - decl:NLAlib.Krylov.GolubKahan.Band.IsExactStoredRun.mul_conjTranspose_mul_conjTranspose_eq_rbki
  rounded:
    contract:
      model_note: The products use [normwise forward and adjoint access](/explore/operation-models/forward-adjoint-oracle/#normwise-adjoint-access).
        Basis extension has its own error parameters.
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.GolubKahan.Band.Certification.original_staticBudget
      - decl:NLAlib.Krylov.GolubKahan.Band.Certification.staticPeak_solveProgram_le_solvePeak
    result:
      assumptions: Assume total rounded extension with parameters $(\eta_0,\mu,\varepsilon)$ at all required dimensions,
        tape draws, and product errors at most $\delta\|\mathbf v\|_2$ and $\delta\prime\|\mathbf v\|_2$. For the numerical
        bounds additionally require $\delta,\delta\prime\le\varepsilon_{\mathrm{mv}}\|\mathbf A\|_2$, $\mu,\varepsilon,\varepsilon_{\mathrm{mv}}\ge0$
        and $\sqrt{3(q+1)\ell}\mu\le\eta_0$.
      accuracy: |-
        The run writes its actual rounded stored history and consumes $n\ell$ tape words. On the nonzero column support, the decoded bases obey

        $$\|\mathbf D(\mathbf U)\|_{\mathrm F}\le\sqrt{3q\ell}\mu,\qquad\|\mathbf D(\mathbf V)\|_{\mathrm F}\le\sqrt{3(q+1)\ell}\mu.$$

        Here $\mathbf D$ is the Gram matrix minus the diagonal support projector, so dropped columns are allowed. Put $h=(\varepsilon_{\mathrm{mv}}+\varepsilon(1+\varepsilon_{\mathrm{mv}}))\sqrt{q\ell(1+\eta_0)}$. With $\mathbf P_{\mathbf U}$ the orthogonal projector onto the computed left range, the returned factors obey

        $$\|\mathbf A-\mathbf U\mathbf S^{\mathsf T}\mathbf V^{\mathsf T}\|_2\le\|(\mathbf I-\mathbf P_{\mathbf U})\mathbf A\|_2+(\sqrt{3q\ell}\mu+\sqrt{1+\eta_0}h)\|\mathbf A\|_2.$$

        This compares with the computed range, not with the exact Krylov range or an exact Gaussian-start error bound.
      sources:
      - decl:NLAlib.Krylov.GolubKahan.Band.Rounded.solveRoutine_meets
      - decl:NLAlib.Krylov.GolubKahan.Band.Rounded.storedBounds_of_storedOut
::: end-implementation

## @procedure

{{ statement:nlalib-krylov-golubkahan-band-solve-23f709a3 }}

The caller supplies five live output buffers with pairwise distinct buffer indices and room for their full lengths. The new basis block continues the stored basis in the same buffer, as required by the extension interface. Rank-deficient starts and dropped columns are represented by zero basis columns.

{{ generated:implementation-source }}

## @contract

{{ generated:arithmetic-model-selector }}

The driver uses three groups of operations: the extension of a stored basis by a block, the products with $\mathbf{A}$ and with its adjoint, and scalar draws from a tape stream. Each has a contract. The selector chooses the contracts for products and basis extension. Their assumptions are stated with the corresponding accuracy guarantees. The work and workspace of every primitive are parameters of the model.

A concrete orthogonalization scheme is a separate program certified against one of the two extension contracts and substituted for the operation by linking. The two-pass Gram–Schmidt extension is such a program.

## @resources

{{ statement:nlalib-krylov-golubkahan-band-certification-original-staticbudget }}

{{ statement:nlalib-krylov-golubkahan-band-certification-staticpeak-solveprogram-le-solvepeak }}

The run consumes exactly $n\ell$ words of the tape. The five output lengths, in the order U, V, G, R, S, are
$$
q\ell m,\quad (q+1)\ell n,\quad \ell^2,\quad
\ell^2\frac{q(q+1)}2,\quad \ell^2\frac{q(q+3)}2.
$$
Resident memory is their sum plus scratch. The packed coefficient arrays retain all extension coefficients; the mathematical band structure does not imply a narrower physical allocation.

::: definition decl:NLAlib.Krylov.GolubKahan.Band.linkedSolveCount name="Counts after substituting an extension program"
If an extension tree E costs at most $\kappa[r,k,\ell]$ at those dimensions, the linked count is the sum of $n\ell$ draws, $q\ell$ forward products, $q\ell$ adjoint products and
$$
\kappa[n,0,\ell]+\sum_{j=0}^{q-1}
\bigl(\kappa[m,j\ell,\ell]+\kappa[n,(j+1)\ell,\ell]\bigr).
$$
This formula counts lower primitive calls; the canonical linked certificate separately charges the complete instruction manifest, including structural instructions.
:::

::: model exact
::: theorem decl:NLAlib.Krylov.GolubKahan.Band.runs_linkedSolve name="Counted exact execution after linking"
Assume exact forward and adjoint products, tape draws, and a total `Meets` proof for E against `exactExtendSpec`. If E has the stated static count bound and a common static scratch bound $w$ for every three-dimensional call and every five-offset frame, and every lower primitive's workspace is at most $w$, the linked execution uses at most the displayed count and $\max(m,n)\ell+w$ scratch cells. It consumes $n\ell$ tape words and decodes to an exact stored run. The five buffers must be live, distinct and large enough. This common bound is quantified over every such extension frame, rather than only the finite calls of one chosen run. The canonical certificate instead computes the linked tree's static peak at its actual dimensions, including its query reservation.
:::
::: end-model

## @results

::: model exact

{{ statement:nlalib-krylov-golubkahan-band-certification-certifies }}

{{ statement:nlalib-krylov-golubkahan-band-isexactstoredrun-mul-conjtranspose-mul-conjtranspose-eq-rbki }}

{{ statement:nlalib-blockkrylov-storedoutput-eq-rbki }}

::: theorem decl:NLAlib.Krylov.GolubKahan.Band.linkedSolveRoutine_meets_exact name="Exact extension substitution"
Replacing every extension call with a tree E preserves the exact driver contract when `extendRoutine E` meets `exactExtendSpec` over the lower interpretation, and the lower products and tape draws satisfy their contracts. The linked routine writes the five blocks of an exact stored run; the theorem does not require an independently specified successful run.
:::

::: definition decl:NLAlib.Krylov.GolubKahan.Band.linkedSolveAlgorithm name="Canonical exact certificate after linking"
Given a lower access model, the exact product and tape contracts, an extension `Meets` proof, and the decidable `wellTyped = true` condition for the linked tree under that model's resources, the library constructs an `Algorithm`. Its specification recomputes the full static instruction budget, scratch, work, span and total resident memory from the linked tree.
:::

::: theorem decl:NLAlib.Krylov.GolubKahan.Band.linked_certifies name="Exact linked program certification"
Under the preceding lower-model and typing hypotheses, the linked program is certified for every admitted real matrix and tape. It returns an exact stored run, consumes the stated sample window and releases its scoped scratch within the recomputed resource bounds.
:::

::: end-model

::: model rounded

The rounded statements are over decoded real words. For every input vector x, the product contracts bound the Euclidean errors by $\delta\|x\|$ for A and $\delta'\|x\|$ for its transpose. The extension contract has parameters $(\eta_0,\mu,\varepsilon)$ and an admitted-dimensions predicate `ok`.

::: theorem decl:NLAlib.Krylov.GolubKahan.Band.Rounded.solveRoutine_meets name="Rounded stored execution"
Under the rounded product contracts, total rounded extension contract and tape-draw contract, the driver meets its rounded specification. At dimensions where `ok n 0 ℓ`, `ok m (jℓ) ℓ` and `ok n ((j+1)ℓ) ℓ` hold for every step $j<q$, live separated outputs of sufficient capacity decode to the executed rounded history. No orthogonality, rank or nonbreakdown premise is needed to establish this history relation.
:::

::: theorem decl:NLAlib.Krylov.GolubKahan.Band.Rounded.linkedSolveRoutine_meets name="Rounded extension substitution"
For any lower extension tree E meeting `extendSpec dec η₀ μ ε ok`, together with the lower product and draw contracts, the linked routine meets the same rounded driver specification. This is a checked generic composition theorem, rather than a new assumption that the linked execution succeeds.
:::

::: theorem decl:NLAlib.Krylov.GolubKahan.Band.Rounded.runs_linkedSolve name="Counted rounded execution after linking"
With the extension count and common workspace hypotheses described above, all required `ok` instances, and the five live distinct output buffers with room, the linked tree satisfies `ConditionalRuns` at `linkedSolveCount` and scratch $\max(m,n)\ell+w$. Its output words decode to `IsRoundedStoredRun` with the same product and extension allowances.
:::

{{ statement:nlalib-isbasisextensionerr-fb78aa8d }}

{{ statement:nlalib-isblockgolubkahanerr-593daa98 }}

{{ statement:block-golub-kahan-orthogonality }}

{{ statement:block-golub-kahan-residual }}

{{ statement:block-golub-kahan-forward-error }}

::: theorem decl:NLAlib.Krylov.GolubKahan.Band.Rounded.storedBounds_of_storedOut name="Accuracy of the actual decoded output words"
Suppose the execution's output decodes to `IsRoundedStoredRun`, both product allowances satisfy $\delta,\delta'\le\varepsilon_{\mathrm{mv}}\|\mathbf{A}\|_2$, the constants $\mu,\varepsilon,\varepsilon_{\mathrm{mv}}$ are nonnegative, and $\sqrt{3(q+1)\ell}\,\mu\le\eta_0$. The decoded U and V satisfy the displayed Frobenius Gram-defect bounds, and their assembled returned factor product satisfies the displayed spectral forward bound. Thus the stored-execution relation feeds a theorem about those same output words. The Frobenius forward bound above is a theorem on the associated mathematical rounded run.
:::

The orthogonality bounds rest on a one-step estimate for the Gram defect under a rounded extension, and the forward bound on a comparison of $\mathbf{Q}\mathbf{Q}^{\mathsf{T}}$ with the range projector of $\mathbf{Q}$; both are listed under Further results.

### Further results

{{ generated:results }}

::: end-model

## @analysis Scope

The [two-pass CGS extension](/explore/algorithms/gram-schmidt/implementations/two-pass-basis-extension/) supplies exact and rounded `Meets` proofs suitable for the generic bridge. This page presents that bridge and its resource hypotheses; it does not select a complete lower access model for a particular CGS2 instantiation, discharge the linked tree's typing condition in that model, and evaluate its full resource manifest into a dedicated concrete certificate. The same distinction applies to the primitive products, whose cost and accuracy contracts are supplied to the driver.

In exact arithmetic the returned product equals $\mathsf{rbki}(\mathbf{A},\Omega,q)$. Gaussian-start bounds on the [randomized block Krylov iteration page](/explore/algorithms/rbki/) therefore apply under their own distributional hypotheses. Tape draws alone do not assert a Gaussian law.

The rounded forward guarantee compares against projection onto the computed left range. This page does not transfer exact Gaussian approximation guarantees to a rounded Krylov range. The rounded results are routine and counted-run theorems; a packaged rounded `Algorithm` certificate is not presented here. The mathematical exact process permits complex scalars, while the stored driver guarantees and rounded extension analysis shown here are real.

## @background

{{ generated:mathematical-method }}

## @guide

{{ generated:source-guides }}
