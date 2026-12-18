# Explorer page design and update process

Design v1 · Algorithm families · 2026-12-18

The implementation schema, shared resource sections, named supplements,
refresh command and presentation audit are available. All 97 ready pages in
the migration use the same schema. Three placeholders have no verified
procedure to render. See the [authoring guide](../../content/README.md)
and [current architecture](explorer-architecture.md). Algorithm theory routes,
application relations and dependency-driven editorial review remain proposals.

## One contract for each page kind

A reader should be able to start at any implementation, select an arithmetic
model and see exactly what follows about its output, at what cost and under
which assumptions. A shared renderer owns the ordering and interactions.
Authors supply mathematical content. A new layout requirement starts with a
change to this contract and a cross-family test.

| Page | Reading order | Owns |
| --- | --- | --- |
| Algorithm | Short purpose and mathematical input/output, Implementations, Theory, Background | Method and choices between variants. Generate both sets of cards with model coverage and one-line summaries. |
| Implementation | Operation model, Algorithm, Costs, Results, Precision in bits when applicable, Source guide, Related implementations | Executable steps, model contracts, resource evidence, correspondence and specialized guarantees. |
| Algorithm theory | Question and headline result, mathematical object, assumptions, results, applications to implementations, proof guide | An analysis of a specified iterate, recurrence or other object. Link each application back to its model. |
| Global Theory | Existing topic structure | Reusable mathematical background spanning methods. |
| Library | Generated declaration reference | Exact Lean statements, sources and dependencies. |

Give each analysis a single home even when several algorithms use it.
Link to it from every relevant algorithm. Keep shared result prose in
`content/statements/` and use existing statement references. An implementation
may have direct results without a separate analysis page. Omit empty groups.
Keep planned coverage visibly distinct from available results.

## Shah EIGH as the implementation reference

Review both [supplied scaling](../../content/algorithms/hermitian-spectral-bisection/implementations/shah-eigh.md)
and [automatic scaling](../../content/algorithms/hermitian-spectral-bisection/implementations/shah-eigh-automatic-scaling.md)
alongside the [implementation design](../../../design/implementation-pages.md)
and [routine design](../../../design/routines.md). Preserve the typography,
bold upright matrices and vectors, math rendering, selector, spacing, source
links and expandable supporting evidence. Capture desktop and narrow-screen
reference renders for each model before extracting components.

* **Operation model** shows the selected arithmetic, access and randomness
  contracts. Keep kernel assumptions adjacent to the guarantees they support.
* **Algorithm** shows input and output, then pseudocode once. Identify supplied
  sketches versus sampled tape entries, and factors versus reconstructed output.
* **Costs** keeps work and memory headings visible wherever measured. Put
  derivations and cost trees in disclosures. Show a total only when evidence
  provides a total with a unit. Preserve separate forward and adjoint counts,
  widths, passes, arithmetic and random draws. Label scratch, retained outputs
  and total peak storage according to what the theorem measures.
* **Results** leads with the selected model's conclusions and hypotheses.
  Include direct results, correspondence, and links to applicable analysis
  sections. Keep lower bounds and sharpness in separately labelled context.
* Switching models updates all dependent fields together. A deep link restores
  the selected model and result. Keep keyboard navigation, readable math,
  stable anchors and access to content with JavaScript disabled.

Use one section owner for each role. Existing Markdown headings and viewer
headings can collide. Move prose into named slots during migration. Select
components by the evidence available to the model. Forbid algorithm ID lists
and new per-page renderers for layout decisions.

## How a result applies

Proposed source for an analysis is
`content/algorithms/<algorithm>/theory/<slug>.md` with kind
`algorithm-theory` and route `/explore/algorithms/<algorithm>/theory/<slug>/`.
Generate the parent list and backlinks. Store the application once on the
implementation's arithmetic model. The following illustrates the relation
shape only. Angle brackets stand for reviewed IDs or text. The current parser
does not accept this extension.

```yaml
arithmetic_models:
  - id: exact
    applications:
      - theory: algorithm-theory:conjugate-gradient/exact
        via: ["<Lean declaration identifying the returned iterate>"]
        parameters: "<initial guess, effective step index, stopping convention>"
        results: ["<stable result group ID>"]
        conditions: "<remaining assumptions for this group>"
```

* **Exact CG.** Prove that execution returns the mathematical iterate with
  the indicated initial state and stopping rule. If execution stops at the
  grade, reconcile that index with the analysis. Show this bridge locally.
  Link to the selected theory results with their additional hypotheses.
  A cost theorem alone establishes no such correspondence.
* **Finite precision.** Keep the general perturbed recurrence and its
  conditional bounds together. For each executable model show the theorem
  producing its perturbation parameters. Put the end-to-end theorem with
  the actual constants, precision requirements, failure probability where
  applicable and stopping assumptions on that model. Cite the specialization
  directly. With only a recurrence bridge, show the conditional analysis
  separately and leave the end-to-end claim open.
* **Shah EIGH.** Preserve each scaling variant's own results and each
  arithmetic model's supplied or derived kernel costs. Create a shared
  analysis page only when there is a reusable mathematical statement.

Resolve each result ID, model and declaration against the pinned library.
Require evidence for each claimed application. Matching names, tags and links
cannot establish implication. A reviewer checks parameter substitution and
remaining assumptions against Lean. A newly added theory result requires an
explicit applicability decision before appearing as an implementation claim.

## Generate or refresh a page

Use this procedure for a person, an LLM or a script. All three produce the
same reviewable source patch. A clean build must work offline from pinned inputs
without an LLM.

1. **Identify.** Take a page key, site revision, library export and requested
   change. Load the existing source, stable UID, aliases, models, shared
   statements and evidence. For a new page scaffold only missing slots.
   Check for existing placeholders and siblings covering the same routine.
2. **Plan.** Report affected pages and reasons before editing. Show unresolved
   references, old and new theorem signatures, model-specific costs and the
   source hashes used to generate the plan.
3. **Author.** Edit Markdown explanations, pseudocode, assumptions, citations,
   result selection and application mappings. Preserve unrelated prose and
   IDs. If the source changed since planning, rebase the patch. An LLM should
   return the patch and a list of claims it could not substantiate.
4. **Build.** Resolve sources and availability first. Generate section shells,
   theorem text, resource displays, navigation, relationships and backlinks
   from the same validated records. Never commit manual edits to build output.
5. **Review.** Run existing math, organization, routine and notation checks.
   Compare the rendered inventory, then review affected models and visual
   fixtures. Record approval against the reviewed inputs. Repeating the
   build with identical inputs must produce the same output and no source diff.

### What updates automatically

Extend the existing `api/v1/editorial-pages.json` export with a build-side
dependency manifest. Key by UID and model, using route fallback during
migration. Record site and library revisions for provenance. Compare actual
input hashes for invalidation so an unrelated commit creates no editorial work.

| Changed input | Rebuild automatically | Review |
| --- | --- | --- |
| Shared template, CSS, JS or layout version | All consumers | Visual fixtures and structural diff once per component |
| Summary, title, availability or URL | Owner, cards, aliases and backlinks | Disappearing destinations and overlapping placeholders |
| Statement prose or selected result group | All inclusions and links | Changed claims and newly applicable models |
| Declaration signature, referenced definition, contract or price | Dependent model sections and summaries | Parameters, assumptions, units and affected prose |
| Missing required evidence | Apply existing availability gates | Block unsupported claims and dangling references |

Compute reverse dependencies from actual references including conditional
ones. Union the old and new graphs to catch removals. Stop propagation when
the consumed field is unchanged. CI should group review items by shared cause,
show source and rendered diffs, and keep unresolved semantic changes pending
until reviewed. Authors can rerun the same procedure on a pending item.
A style change alone should never trigger a rewrite of mathematical prose.

## Baseline and rollout

Run from `explore/` against two built Explorer roots. Choose a fresh snapshot
path. This read-only comparison uses the editorial registry and rendered HTML.

```sh
python3 audit_presentation.py --site "$BASE_SITE" --save /tmp/explorer-base.json
python3 audit_presentation.py --site "$HEAD_SITE" --compare /tmp/explorer-base.json --review
```

The local December 18 preview had 10 implementation pages with fixed work
sections, 87 with disclosures and 3 without work sections. A disclosure can
start open. The renderer in `theorem_viewer.py` selected resource headlines
by three algorithm IDs. The inventory measures structure, selected assets,
links and text fingerprints. It cannot verify visual parity or mathematical
validity. See also the [coverage audit](implementation-presentation-audit.md).

1. Freeze Shah fixtures. Resolve duplicate CG headings. Review FOM and block
   CG placeholder siblings, redirect superseded URLs and preserve distinct
   planned variants. Check old links and UIDs before retiring any entry.
2. Extract the shared shell behind both existing implementation block forms.
   Pilot Shah, exact CG and LSQR. Require one heading per role, consistent
   selectors, correct units, no invented totals and no loss of evidence.
3. Add the analysis schema, routes and generated relationships. Pilot exact CG
   and a perturbed recurrence. Test that adding an exact result flags the
   relevant application for review without changing rounded guarantees.
4. Add dependency reports and CI gates. Change a variant-specific kernel
   assumption in a fixture and check that only its consumers require review.
   Remove a required declaration and check that the claim cannot survive.
5. Migrate by component across families. Check links, accessibility and
   before/after snapshots for every batch. Remove legacy branches once all
   consumers pass. Make the contract tests mandatory for new pages.

## Layout review for each migration

A fixed section count alone cannot establish a shared layout. The first CG
migration left a result-ID selector in CSS and legacy preview fragments
after the structured result. Both survived the structural audit.

1. Serve the built pages from the same snapshot. Check Shah EIGH and the
   candidate side by side through the footer. Inspect dividers, backgrounds,
   field padding, input labels, expandable evidence and any missing-data copy.
2. Exercise every arithmetic model. Check the number of input tables and
   entries, initialization before the loop, the work units, memory scope and
   model-specific conclusions. Verify fragment links and reload the selection.
3. Run the browser comparison on desktop, mobile and with JavaScript disabled.
   Add the candidate to the browser fixtures when it introduces a new layout
   case. Preserve the existing Shah fixture as a reference. Use the Python
   test suite to enforce that shared styles never select individual result IDs.

```sh
python3 tests/check_implementation_browser.py --site "$HEAD_SITE" --chromium "$CHROMIUM"
```
