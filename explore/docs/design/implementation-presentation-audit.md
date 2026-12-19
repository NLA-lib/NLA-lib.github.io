# Implementation presentation review

## Reference pages

Use these examples to decide where a claim belongs. Start from the actual
routine and its theorem statements. Match the relevant fields, including
the evidence for each selected model.

| Question | Reference | Check |
| --- | --- | --- |
| What changes when we switch arithmetic or storage? | [Ordinary CG](../../content/algorithms/conjugate-gradient/implementations/ordinary.md) | The initial guess, matrix access, arithmetic assumptions and conclusion match each other. The exact iterate and perturbed recurrence have separate analyses. A dense array appears only in the stored variant. |
| What changes when randomness is part of the program? | Late-truncated generalized Nyström with [supplied sketches](../../content/algorithms/late-truncated-generalized-nystrom/implementations/batched.md) and [tape draws](../../content/algorithms/late-truncated-generalized-nystrom/implementations/gaussian.md) | Both return the same factor shapes and make the same requests. Charge draws and temporary sketch buffers only in the tape variant. State the law separately from pointwise execution. Dense materialization is optional. |
| How does shared numerical theory apply to a particular implementation? | [Shah’s EIGH](../../content/algorithms/hermitian-spectral-bisection/implementations/shah-eigh.md) | Keep the accuracy argument in the [analysis](../../content/algorithms/hermitian-spectral-bisection/analyses/shah-eigh.md). Put kernel hypotheses, precision, workspace, failure probability and the resulting guarantee on the implementation. |

### Review a new or changed routine

1. Read the Lean program, the initial buffers, the models, the output predicate
   and the theorem hypotheses. Describe the method once on its overview.
   Give each materially different program its own implementation. Put shared
   mathematical arguments on an analysis page and reusable results in Theory.
2. Rebuild the record from the [schema](../../content/README.md#structured-implementations-and-results).
   Share a field only if it holds for every variant. Use the registered model
   when a certificate connects it to the program. A supplied kernel contract,
   a primitive compatibility check and a full algorithm certificate carry
   different guarantees.
3. Check the input, output, initialization, pseudocode and stopping rule.
   Put the actual routine first in `algorithm_sources`. Keep matrices and
   vectors bold in formulas. Declare unambiguous symbol roles in `notation.json`.
4. State the work unit and the cost convention for each primitive. Distinguish
   instructions, local arithmetic, passes, product columns and tape draws.
   Separate resident inputs and outputs from peak scratch. Identify excluded
   primitive workspace. Cite count and storage proofs under `cost_sources`.
   For quantities read directly from a loop, state that basis explicitly.
5. Put the returned-value theorem under `sources`. Give finite execution
   its own conditions and source. Verify which program and parameters satisfy
   any shared theory. Do not transfer a guarantee between model choices by
   matching names or formulas. Follow [ordinary CG](../../content/algorithms/conjugate-gradient/implementations/ordinary.md)
   for the [analysis binding](../../content/README.md#connecting-a-model-to-shared-results).
   Compare each model's expanded statement list with its analysis page.
   Check the exact iterate index and retain each specialized rounded bound
   with the conditions and proof for the program that supplies its parameters.
6. Run `python3 refresh_implementation.py FILE`, the Explorer tests and
   `node tests/check_notation.cjs`. Build against the intended extraction.
   Run `python3 audit_organization.py --site SITE` and `audit_math.py` as
   described in the [authoring guide](../../content/README.md). Check the model picker, generated map,
   cost evidence and analysis links in the built site. Recheck conditional
   fields with an older snapshot when adding a declaration.

## Reviewed snapshot

At NLAlib `20aee2c111` there are 91 ready implementation pages, seven retired
routes with successors and one planned variant, selective Lanczos
reorthogonalization. The 98 implementation records cover 114 primary model
choices plus nine choices for secondary results. The 65 primary choices
bound to registered algorithm certificates all cite finite execution.
Three other choices check library primitives, 20 use custom contracts and
26 present routine-level assumptions or specializations. These categories
describe the evidence attached to the page. See the [model inventory](organization-audit.md)
and [operation-model review](routine-operation-model-audit.md).

The tests check field placement and availability. The published-evidence
test checks that each batched certificate occurs in both an additive-bound
statement and its own finite theorem. Natural-language equivalence to the
Lean statements still needs mathematical review. A linked budget can be
looser than the arithmetic formula on a page.

## Prior reviews

The dated observations below describe earlier snapshots. Use the inventory
above for current coverage.

Reviewed against published core `f329b7ffe514ce49cea33c00eb9f265a76447497`.

This is a presentation review, separate from the mathematical coverage audit. Coverage means
that an actual statement is rendered somewhere in the explorer. It does not establish that
important guarantees have readable summaries on the relevant implementation page, or that
all existing execution models have been connected to the arithmetic selector.

### Confirmed gaps

- Spectral bisection: `spectral-bisection-diagonalization-simple` was rendered on the canonical
  method page, but the Shah implementation showed only execution correspondence and a
  conditional accuracy transfer. Added the explicit precision theorem, parameter choices,
  floor/range conditions and numerical guarantee to the implementation, with source details.
  Moved the three numerical result groups from the strategy overview to this implementation;
  a stable overview URL does not make this a canonical exact-arithmetic method.
  The precision requirement is not a total bit-operation complexity theorem. Existing
  bounded-format and realizability results still need their own readable presentation.
- PCG: the standard implementation exposes exact arithmetic only. The source also contains
  stored rounded certificates (`NLAlib/Krylov/CG/HSPCG/FinitePrecision/StoredCertificate.lean`);
  these are not yet presented as implementation/model choices. This is a missing presentation
  of existing certificates, not a claim of a new convergence or stability theorem.
- Ordinary Lanczos: the ready page presents exact matrix-free execution. Stored and rounded
  certificates exist and are acknowledged in prose, but their models and detailed guarantees
  are not curated on that page.
- Lanczos with full reorthogonalization: the implementation page renders generated results,
  including orthogonality, backward-model and Ritz guarantees. It still lacks readable
  pseudocode and operation/storage/accuracy summaries tied to its particular execution model.
- Two-pass classical Gram–Schmidt: `gram-schmidt-cgs2-twice-is-enough` is rendered on the
  canonical Gram–Schmidt page. It needs a distinct two-pass presentation; it must not be
  advertised as a guarantee of the exact modified Gram–Schmidt implementation.

#### Changes against library `5f2caad95458ad99d8b0e1f377bdce6feeb63eca`

These three points were checked against that snapshot only; the rest of this review still
refers to the core named at the top.

- Ordinary CG, ordinary Lanczos and Shah's spectral bisection now state their rounded
  operation-count theorems in authored blocks: `cg-scalar-rounded-operation-count-energy-error`,
  `lanczos-scalar-rounded-operation-count-ritz-residual` and
  `spectral-bisection-operation-count-accuracy`. The CG and Lanczos theorems are for stored
  scalar programs, so they have their own section and are not choices of a model selector.
- PCG: the implementation page no longer says that the library has no rounded theorem. It
  links `HSPCG.Rounded.solve_writes`, `HSPCG.Rounded.Stored.algorithm` and `countedAlgorithm`.
  A readable statement of the stored certificate and of its closed count is still missing.
- The finite-precision run-model results (13 `cg-*` and 13 `lanczos-*` result groups) are on
  the theory page `finite-precision-krylov` and on no implementation page. Stating one on an
  implementation needs its bridge from that program's execution to the run model.

#### Changes against library `cleanup/smalleig` at `2abd9136`

These points were checked against that snapshot only (the SMALLEIG stage, not yet on main).

- Finite-precision shifted QR (BGS II) is ready. The eigenvalue-only oracle program of that
  snapshot was later removed from the library; see the current state below.
- Randomized shifted inverse iteration (BGS III), a new implementation of inverse iteration:
  Theorem 1.1 (`small-eig-backward-error`, unconditional), Corollary 1.3
  (`small-eig-forward-error`), the certificate `smallEigAlgorithm` and its one-run theorem. The
  guarantees of its blocks (`RHess`, `OneEig`, `DistSpec`, `Decouple`) are not presented.
- Theory: `pseudospectral-shattering` (new) and Ostrowski–Elsner on `perturbation-theory`. The
  shattering ingredients carry no `Result:` ids in the library, so they are placed by declaration.

#### Changes against library `main` at `0c19b744`

- BGS II has one program under two models: any small-block Schur solver
  (`shifted-qr-rounded-schur-any-leaf`) and the BGS III program (`shifted-qr-rounded-schur`, the
  unconditional eigenvalue corollary and `shqrSmallEigAlgorithm`). The output is a Schur pair.
- BGS III states the Schur output, the leaf contract and the current certificate numeral.
- New implementation page `dense-schur`, "BGS + Dense Schur (end-to-end)", with the same two
  models and the `dense-schur-*` results. It also states the verified single-shot solver
  (`verified-schur-*`) and the generic residual check.
- The shattering page and the BGS II and III pages use the gap tail record
  $(2048e, 11/3, 2/3, 2)$.

There are 26 implementation pages: 12 marked ready in their headers and 14 outline/placeholder pages. The latter
are not evidence of missing proofs by themselves: some have mathematical results without a
matching certified execution, and some have existing certificates awaiting presentation.
The review above identifies concrete gaps; it is not an assertion that every prose statement
or all execution-model combinations have been exhaustively reviewed.

- Late-truncated GN: the page highlighted an older sufficient sketch-size bound and mixed
  notation from authored and generated statements. The published snapshot already contains
  the stronger sufficient regime of range width at least 200k/epsilon and co-range width at
  least 14 times the range width. The page now leads with that theorem and distinguishes
  the hard-instance lower bound, using the same GN and rank-truncation notation throughout.

### Review criteria

For each implementation, review its actual source guarantees and ask whether the page explains:

1. The algorithm and the exact quantity or approximation returned.
2. Work and storage, with the arithmetic costs and representation explicit.
3. Accuracy or convergence, including precision, probability, range and stopping assumptions.
4. Which statements concern a mathematical run model and which certify stored execution.
5. Which proved arithmetic/representation alternatives are exposed, and which remain uncurated.

A generic result listing establishes discoverability, not completion of this checklist.

### Dense factorization presentation against `e207eefa`

Reviewed the dense implementation pages against published library snapshot
`e207eefa3d0c91354b42affc0bfcd982a3b05807` (2026-11-26).

Twelve implementation pages are now ready across LU, PLU, PLUQ, Cholesky,
diagonal-pivoted Cholesky and LDL. The task groups in Matrix factorizations and
Linear systems link to the applicable methods. Existing LU and PLU standard URLs
are preserved. The site currently has 36 implementation pages: 24 ready, three
outline and nine placeholders; those statuses describe presentation coverage.

The dense review checked actual instruction order, column-major layouts, stored
current-position pivot histories, input domains, empty and singular cases, unit
instruction counts and caller-plus-scratch storage. It corrected operand order
in residual updates and distinguished the actual blocked-LU-to-Cholesky scaling
adapter from a textbook tiled Cholesky algorithm.

Only ordinary right-looking Cholesky presents guarded finite-range and
additive-underflow guarantees. Standard-rounding LU pages retain bounded exact
index literals and the library's componentwise factor-error expression; their
rounded routine judgments are distinct from the exact boxed certificates.
Threshold and fixed-original-scale pivoting expose reviewed exact models only.
Scaled pivoting does not claim an unweighted unit multiplier bound. LDL excludes
zero original Gaussian pivots and does not claim a general symmetric-indefinite
pivoting algorithm. No page claims universal native IEEE accuracy or bit costs.

Implementation listings and definition values are shown only after extraction
source fingerprints and the full declaration prefix match. Theorem proof bodies
are never displayed. These source disclosures supplement the readable reviewed
pseudocode and source-backed statements; they do not establish execution or
accuracy merely by association. The ordinary-CG source adapter gap is separate
and is not repaired by this dense presentation work.

Validation for this update: the matching published-data build, all 150 website
regressions (eight optional integrations skipped), 2,820 authored KaTeX equations,
and organization audit pass. HTTP checks cover all twelve implementation routes,
verified source disclosures, model selectors and all six method links from the
factorization task. The broad mathematical audit has the same findings under
unchanged baseline content: four unplaced named results, one unplaced tagged
method, and 607 legacy inline-signature checks incompatible with the current
separate statement pages. This update adds no findings and changes no audit rules.
Browser QA was unavailable because the environment lacks Chromium system libraries.

### QR presentation against `e207eefa` (2026-12-01)

The QR overview and matrix-factorization task now distinguish classical and
modified Gram–Schmidt, two-pass basis extension, full mathematical Householder
QR, and Hessenberg Givens QR with its stored row-rotation component. Classical
Gram–Schmidt is no longer a placeholder. The modified implementation also
presents its exact scalar lowering. All three Gram–Schmidt pages show verified
source definitions, arithmetic contracts, work/storage scope and accuracy.

The new Householder and Givens method pages present mathematical constructions
without labeling them complete stored factorization drivers. The Givens kernel
has its own exact scalar implementation page. CGS preserves the incoming lower
triangle of R and its backward reconstruction bound assumes nonzero decoded
diagonal entries. MGS returns basis columns, not stored R. CGS2 remains a basis
extension; generic linked block Golub–Kahan composition theorems exist, but a
concrete instantiation is not presented here.

Validation: the matching published-source build passed; 157 regression tests
passed with eight optional integrations skipped; all 7,179 authored KaTeX
expressions passed; the organization audit found no issues across 167 pages.
Rendered checks cover eight QR/GS routes, internal links, pinned snapshot
references and implementation source disclosures. The environment's previously
identified browser-library limitation remains; no visual browser QA is claimed.
No Lean proof, extraction snapshot, audit baseline or check policy changed.

The [remaining-family inventory](qr-and-family-coverage.md) separates further
presentation work from substantial missing driver projects.

### Combined implementation coverage (2026-12-01)

The same branch now extends the QR pass with five reviewed presentations:
bottom-up Hessenberg reduction, its stored-accumulator wrapper, the existing
block Golub–Kahan driver, capped Newton–Schulz matrix sign, and stored scalar
zero-start PCG. Four implementation pages are new; the existing Golub–Kahan
page is expanded. The site has 171 authored pages and 41 implementation pages:
32 ready, one outline and eight placeholders.

The Hessenberg pages preserve the rotation-log representation, bottom-up
orientation and scalar-model constants, without inventing a total instruction
or scratch certificate. The accumulator is supplied by the caller and need
not be the identity or become exactly unitary after rounded replay. The
Golub–Kahan page exposes generic exact and rounded linking and decoded-output
accuracy; it preserves typing, admission and global common-workspace
hypotheses and does not imply Gaussian rounded approximation from tape draws.

The matrix-sign page keeps multiplication as a supplied primitive and
distinguishes total capped evaluation from its conditional stored-output
accuracy theorem. The new PCG page describes the scalar-only zero-start
program, instruction polynomial, physical rounded prefix and spectral/precision
window. A cap exit is not a convergence certificate, and the recurrence
residual is not silently equated with the true system residual.

Source rendering now supports verified Lean equation-clause definitions as
well as `:=` values. The module fingerprint, full declaration-prefix,
allowed-kind, admission and HTML-escaping checks remain in force; theorem
proofs remain excluded. A regression checks both valid equation bodies and
unverified, admitted, theorem and signature-only rejection.

Validation uses the same `e207eefa` source snapshot: 161 regressions pass with
eight optional integrations skipped, 7,300 authored math expressions pass
KaTeX, and the organization audit reports zero issues across 171 pages.
Independent source reviews covered all five expanded presentations and the
renderer guard change. No library proofs or audit baselines changed. Visual
browser QA remains unavailable for the environment reason recorded above.
