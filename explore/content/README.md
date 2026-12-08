# Editing the explorer

These Markdown files are the editable source of the new explorer. The old topic
navigation is replaced. HTML, relationship lists, theorem signatures, and the full
Library reference are generated at build time.

Start with `tasks/eigenvalues.md` for task-specific organization,
`algorithms/lanczos/index.md` for a shared algorithm, or
`theory/matrix-polynomials.md` for a theory page belonging to two subjects.
`algorithms/conjugate-gradient/index.md` shows editable theorem prose backed by
extracted Lean statements.

## Choosing where a guarantee belongs

A canonical URL is a stable navigation identity. It does not establish that its subject is
a canonical mathematical algorithm. Only genuinely canonical mathematical methods get
separate exact-arithmetic theory on their method pages. CG's mathematical iterate is an
example: implementation recurrences link to that analysis through correspondence results.
PCG has its own mathematical hypotheses and analysis. An exact randomized estimator such as
GN can also have mathematical probability bounds on its method page.

Specific numerical algorithms keep their own analysis with their implementation. Shah's
spectral-bisection solver is randomized and finite precision; its precision, probability,
parameter choices and numerical error theorems belong on its implementation page. The
spectral-bisection overview introduces the strategy and links to implementations. Do not
create a fictional canonical exact solver just to fill a standard page template.

Reusable mathematics belongs on theory pages. Task pages own discovery groups; the same
method can appear in different groups under different tasks, with one stable method URL.
Conceptual families do not impose a uniform classification on every task.

Task pages present general lower bounds for the task within an explicit access or query
model. Lower bounds for a particular algorithm belong on that algorithm's own page.

For a concrete algorithm, explain its instructions and output, Operations and Storage, and
Accuracy. Put facts independent of arithmetic above any model selector; expose a model only
when its implementation and theorem connection have been reviewed. A stored representation
can change both the algorithm and its costs, rather than just its rounding parameter.

Distinguish exact correspondence, a theorem about a numerical run model, and a guarantee
of stored execution. State the bridge assumptions instead of inheriting accuracy from a
related algorithm. A sufficient precision in bits is not a full bit-operation count: the
latter also needs bit costs for arithmetic, kernels and sampling. Give actual cost formulas,
parameter requirements and norms, rather than saying that a run meets its stated budget.

## Coverage and presentation are separate reviews

The mathematical audit checks extraction, source identity, actual result placement and
snapshot continuity. A result rendered anywhere in a selected page passes that placement
check. This does not establish that the most important guarantees are prominent on the
right implementation page, that all proved model choices are exposed, or that authored
prose is mathematically equivalent to its linked Lean statement.

Review each page's headline guarantees separately:

1. Identify its exact mathematical object or particular numerical algorithm.
2. Check the source for correctness, convergence/error, precision/range, randomness, work
   and storage guarantees that apply to that object and model.
3. Explain the principal results in authored blocks, preserving material assumptions.
   Distinguish an upper guarantee from a lower-bound example and alternative parameter regimes.
4. Use consistent notation across definitions and statements. When choosing a primary result
   in `results.toml`, review sharper existing bounds rather than relying on extraction order.
5. Retain further results in generated disclosures and precise statements in the Library.
   Do not substitute a long result listing for the headline explanation.
6. Record incomplete model presentations explicitly. A placeholder does not imply missing
   mathematics; a ready page is not a claim that every proved model has been curated.

The [presentation review](../docs/design/implementation-presentation-audit.md) records known
gaps. Keep it separate from the [coverage report](../docs/design/mathematical-coverage-audit.md).
The library-side [contributor guide](https://github.com/NLA-lib/NLAlib/blob/main/docs/contributing/explorer.md)
describes source metadata, theorem scope and the publication handoff.

## A page

```markdown
---
kind: algorithm
id: my-method
title: My method
summary: The question this method answers.
status: placeholder
theory: [spectral-theory, krylov-spaces]
---

Write an introduction here. Ordinary Markdown lists, links, code, and $math$ work.

## Implementations

{{ generated:implementations }}

## Mathematical background

{{ generated:theory }}
```

Add a mathematical algorithm under `algorithms/<id>/index.md`; add an implementation under
`algorithms/<algorithm>/implementations/<id>.md`, with `kind: implementation` and
`algorithm: <algorithm>` in its header. File locations are for contributors;
identities in the header determine canonical URLs. Family pages use `kind: family`
and live under `families/<id>.md`; algorithms name their `families` in the header.
Implementation pages link to their mathematical method with
`{{ generated:mathematical-method }}`; its prose and theorems are authored once.

Kinds: `family`, `algorithm`, `implementation`, `task`, `theory`, `index`, `home`.
Statuses: `ready`, `outline`, `placeholder`.
Status describes the curated page,
not whether an algorithm or theorem exists in the library.

## Algorithm names and abbreviations

Base method titles give the full name followed by the established abbreviation, such as
Generalized Nyström (GN), Randomized subspace iteration (RSI), Randomized block Krylov
iteration (RBKI), Nyström subspace iteration (NysSI), and Nyström block Krylov iteration
(NysBKI). Use the short form after it has been introduced.

Variant titles use the modifier and the base abbreviation: Late-truncated GN,
Late-truncated RSI, Late-truncated RBKI, and Late-truncated NysBKI. Introduce established
variant aliases such as TGN and ETGN in the opening prose and retain them in search aliases.
Avoid inventing a new abbreviation for every variant. Family titles describe the family;
expand member abbreviations in their introductions.

Algorithm names inside mathematics use lowercase sans-serif, for example `\mathsf{gn}`,
`\mathsf{rsi}`, and `\mathsf{rbki}`. Formal Lean identifiers keep their source spelling.

## Relationships and generated metadata

The arithmetic-models page uses `{{ generated:operation-models }}` to present the library’s
preferred profiles, allowed calls, queries and optional dense-kernel assumptions. Their source
is `docs/ops-models.toml` in NLAlib. Extraction checks its references and the dense constructor
list. The Explorer publishes the snapshot’s registry as `api/v1/operation-models.json`.

- **Task pages own placement.** The Algorithms entry point lists tasks. Each task
  defines its own ordered `groups` in front matter and renders them with
  `{{ generated:task-groups }}`. Group names, depth, and descriptions need not be
  uniform across tasks. The same algorithm can belong to differently named groups
  in different tasks, using the same canonical URL.
- `algorithms` inside a group lists canonical method IDs in display order.
  Optional `summaries` overrides a card's description for this task without
  changing the method page. Optional `family` links a shared conceptual reference;
  it does not automatically insert every member of that family into the task.
- Algorithm task-membership backlinks are derived from these groups. Do not
  duplicate `tasks` lists on canonical algorithms. Legacy explicit task membership
  remains supported for tasks without groups.
- An algorithm's `families` list links shared conceptual family pages. These
  global references are independent of task-local grouping.
- Its `theory` list supplies background links and each theory page's reverse
  "Used by algorithms" list.
- `uses` names component algorithms. A composed method has its own canonical page;
  the component's applications list is generated automatically.
- Theory pages use `parents` for overlapping subjects and `prerequisites` for
  mathematical dependencies. Neither creates a duplicate page.
- `library_algorithm: lanczos` identifies the extracted algorithm and collects its result IDs.
  Set `library_results: false` to keep that identity while selecting only explicit
  `result_ids` for this method, rather than collecting related methods' results.
- `module_prefixes: [NLAlib.Matrix.Norms]` selects extracted definitions and result
  groups from matching modules. `result_ids` adds exact named results; `result_prefixes`
  selects result-ID prefixes. `search_aliases` adds discoverable method names.

Generated sections are single lines of `{{ generated:<name> }}`. Available names:
`entry-points`, `tasks`, `task-groups`, `families`, `algorithms`, `implementations`, `mathematical-method`, `theory`, `theory-topics`,
`subtopics`, `parent-topics`, `prerequisites`, `used-by`, `components`, `applications`,
`task-membership`, `results`, `definitions`, `library-counts`, `library-index`,
`arithmetic-model-selector`.

Implementation pages can show the actual Lean routine bodies after their readable
pseudocode. Declare the definitions explicitly:

```yaml
implementation_declarations:
- NLAlib.LU.factorPartial
- NLAlib.LU.pivotedLoop
```

Then insert `{{ generated:implementation-source }}` in the Algorithm section. The resulting
"Lean implementation" disclosure uses complete definitions from fingerprint-verified source,
with links to the exact published files. Unknown, admitted, theorem, or unverified selectors
reject the build instead of producing an empty implementation. This is source provenance;
correctness, admissible inputs, and resources still require their own linked statements.
Definition evidence in the Library also offers its verified value in a disclosure. Theorem
evidence continues to show signatures only, never proof bodies.

For example, one task can use:

```yaml
groups:
- id: krylov
  title: Krylov methods
  summary: Compress the operator and extract Ritz approximations.
  algorithms: [lanczos, arnoldi]
  summaries:
    lanczos: Build a tridiagonal compression for a Hermitian operator.
```

Another task can place `lanczos` under `Shared recurrence`, with a quadrature-specific
description. No second Lanczos page is created. Unknown method IDs, duplicate group
IDs, and dependency cycles reject the build.

Theory subject hubs should navigate to subtopics rather than import every theorem
under a broad module directory. Leaf pages select the modules or results that match
their mathematical scope. Algorithm tags can include relatives: use
`library_results: false` and explicit `result_ids` when necessary to keep a method's
results distinct from compositions and arithmetic-specific implementations.

The CG adapter additionally supplies `cg-definition`, `cg-resources`, one
`cg-accuracy-<model>` for each model it has a theorem for, and `cg-coverage` for the
variants without rounded theorems. They are built from matching core source metadata;
the model selector, the model blocks, prose, headings, and placement are Markdown-owned.

## Editable statements with generated Lean details

```markdown
::: theorem result:cg-chebyshev-bound name="Chebyshev convergence"
Write the readable statement here, including its hypotheses and $math$.
:::
```

The result ID supplies its primary Lean declaration, exact signature, and GitHub
source link. `decl:<full-name>` selects a declaration directly. The `name` option
is optional when the library record has a useful title. An optional `id=anchor`
adds a stable link target. The body is editorial prose;
editing it does not change the formal theorem.

`generated:results` presents the remaining selected results as expandable theorem
or definition rows. Opening a row shows its source documentation; a second
disclosure contains the exact Lean statement and GitHub source information. The
renderer omits results already explained in an authored statement block and merges
rows with the same primary declaration. Admission-reported declarations are labeled
as statements rather than theorems. These rows have stable copyable links.

Use lowercase sans-serif mathematical names for algorithms: `\mathsf{gn}`,
`\mathsf{rsvd}`, `\mathsf{cg}`, `\mathsf{pcg}`, and `\mathsf{nystrom}`.
Ordinary operators such as trace and span retain their operator notation. Lean identifiers
in code and extracted statements retain their exact source spelling.

Use authored blocks for the main results and their reader-facing explanations.
Use the generated rows for additional results whose complete documented hypotheses
should remain available in place. Formal definition indexes start collapsed.

An explanatory definition can omit a source:

```markdown
::: definition name="A useful concept"
An authored mathematical definition.
:::
```

An unsourced theorem is rejected. Unknown result/declaration names, wrong statement
kinds, missing relationships, duplicate routes, and unknown generated markers reject
the build. Metadata associations never establish an execution or accuracy guarantee.

## Structured implementation theorems

Lead each ready Ops implementation with a block labeled `Main theorem`, before the first section heading. Give it a title that names the mathematical conclusion. Select the model for which the implementation and the cited results apply. Fill the following four sections for that model.

### Algorithm

1. **Inputs.** Give each input a named row with its type, shape and meaning. Identify caller-supplied parameters and buffers. Distinguish accuracy requests from the internal parameters computed from them.
2. **Outputs.** Give each returned object a named row with its type and shape. Identify overwritten inputs, status values, and the values returned on an early or failure exit. Write matrices and vectors in bold upright type throughout the theorem, including the pseudocode, using forms such as `\mathbf{A}` and `\mathbf{x}`. Keep scalar entries, dimensions and indices italic.
3. **Pseudocode.** Give enough detail to implement the program using the selected primitives. Show initialization, loop ranges and nesting, indexed operands, destinations, update order, branch predicates, stopping rules and returns. For a randomized step, specify what is drawn, its distribution under the theorem's hypotheses, its shape and where it is used. A reader should be able to translate each step into an assignment, control statement or call with a defined interface.
4. **Linked operations.** When the selected link table replaces operations, list those replacements **inside Algorithm**. For each, name the operation as it appears in the pseudocode, the concrete routine that implements it, and its source. Identify any remaining abstract calls in the listing. Use model-specific `algorithm` Markdown for the list and cite the program, link table and implementing routines in `algorithm_sources`.

### Guarantee

Write the statement in the order in which a caller can use it:

1. **Fix the problem and requests.** Quantify over the admitted input and dimensions. Fix the requested tolerance $\varepsilon$ and failure budget $p$ with their admissible ranges when the result uses them.
2. **Choose the parameters.** Define the rounding precision, iteration caps, sample sizes and thresholds as functions of the inputs. For a long schedule, put intermediate definitions in the expandable `parameter_definitions` field and link the implementing declaration. Say which choices the caller makes before any randomness is drawn. State the remaining input, arithmetic and oracle hypotheses.
3. **State the conclusion.** Name the returned objects, the error or residual bound, the norm, and the probability of the event when proved. For a randomized solver, state the probability over the original draw law and define success from the returned answer. Include every rejection, fallback or failure to return in the accounting. Put an optional checker in a separate certificate. When only checker soundness is proved, identify the missing success bound and headline the strongest result actually proved. Bind the headline to the program and model in its proof. For an exact deterministic routine, use its actual inputs, hypotheses and equality.

Write the hypotheses and conclusion as a short paper theorem. Put the first two steps in `assumptions` and the conclusion in `accuracy`. Put long schedules in `parameter_definitions` and distinguish any open numerical target outside the theorem. The parameters here must be the ones used in Algorithm and Costs.

### Costs

Put **total worst-case work for the entire algorithm** in a table row. Use the parameter choices from Guarantee to express the headline in the input dimensions and requested accuracy wherever possible. Keep a failure budget, conditioning assumption or oracle price visible when the bound depends on it. If a cap remains free, state the bound in that cap. Put the pre-substitution formula or exact polynomial in the detail when it helps explain the headline.

- **Scalar arithmetic.** Report arithmetic work in big O, including the scalar work inside linked routines. Use an expandable arithmetic subtotal with child rows for the relevant primitives, each giving its whole-algorithm big-O count. Give draws, queries and bookkeeping their own groups when the model charges them. Exact constants and proved zero counts may appear in the detail.
- **Dense operations.** Give **each abstract kernel its own child row under total work**. The closed row shows that kernel's **total work over all its calls** in the theorem's parameters. Opening it shows the operand shapes, the assumed work price for one call at those shapes, and the multiplicities or size bounds used to obtain the row total. For a kernel with price $w(s)$ at shape $s$, bound the sum of $w(s)$ over every call in the run. When block sizes depend on earlier splits, use the proved bounds on the sequence of shapes. Report arithmetic outside the kernels separately in big O. The headline total includes each contribution once.

An `operations` table supplies the cost section on its own. Use a single total as the parent of its contributions. Nest scalar primitives under the arithmetic subtotal in either model. Charge a routine implemented in scalar instructions there, including any explicit triangular substitutions. Keep derivations and scope in the expanded entries. Each `operations` row uses `name` and `count` for its closed summary and `guarantee` for its expanded explanation. Set `operation_measure: work` for a table of weighted totals so the amount column reads “Total work”. Use nested `operations` for the arithmetic breakdown. Identify the source of a component bound. Where only an aggregate theorem is available, keep the proved aggregate and identify any component price or total that is still unspecified.

### Memory

Use `peak_by_format` for one row per storage type, with its contents and peak live amount in words or bytes. Count caller-owned buffers once, add simultaneously live scratch, and state any assumption on caller-supplied capacity. If an abstract kernel supplies only a workspace bound in bytes, give it a row and count the active call once. Charge scratch in a linked kernel to its actual word format. A short `memory_notes` sentence can give a combined byte bound and define word widths. Where only part of the footprint is known, give its scope explicitly.

### Authoring skeleton

Replace the placeholders with the selected program's objects and bounds. Share fields only when they describe every displayed model. Model-specific fields add to the shared content. Repeat the dense-kernel row once per abstract kernel, and the storage row once per format.

```yaml
id: <stable-anchor>
label: Main theorem
title: <mathematical conclusion>
input:
- name: <input symbol>
  type: <type and dimensions>
output:
- name: <output symbol>
  type: <type and dimensions>
algorithm: |
  <implementable pseudocode>
algorithm_sources: [decl:<program>]
models:
  <model-id>:
    algorithm: |
      **Linked operations**

      - <operation in pseudocode> → <concrete routine>
    algorithm_sources: [decl:<link-table>, decl:<implementing-routine>]
    assumptions: |
      Fix <inputs, dimensions and applicable accuracy and probability requests>.
      Choose <parameters> by <formula or schedule>. Assume <remaining hypotheses>.
    accuracy: <returned objects, conclusion and applicable probability or acceptance condition>
    operation_measure: work
    operations:
    - name: All operations
      total: true
      count: <whole-algorithm work after parameter selection>
      guarantee: <which computations are included and how their costs add>
      operations:
      - name: <abstract kernel>
        count: <whole-algorithm work for this kernel>
        guarantee: <call shapes, assumed work per call and how the calls sum to this bound>
      - name: Scalar arithmetic
        count: <whole-algorithm arithmetic in big O>
        guarantee: <scope of the arithmetic charge>
        operations:
        - name: <scalar primitive>
          count: <whole-algorithm count in big O>
          guarantee: <where this work is incurred>
    peak_by_format:
    - name: <storage type>
      holds: <contents>
      peak: <peak live bound and units>
    sources: [decl:<supporting-theorem>]
```

Omit the linked-operations list for an implementation with no replacements. Use only the cost rows applicable to the selected model. Software headlines in `software_data/implementation_theorems.yaml` use the same template and take their pseudocode from the pinned program record.

The `models` keys come from the page's `arithmetic_models`. Use `model_note` for a short identification of the signature or implementation beside the selector. When an implementation first appears in a later snapshot, identify its declaration with `requires_program` in the model's front matter. Where a library change affects an individual row or paragraph, `if_declaration` selects its `present` or optional `absent` value from the extraction. Use `finite_execution.source` and `finite_execution.statement` for a finite-execution theorem and its precise hypotheses and conclusion. A list supports several such guarantees in one model. Keep guarantees supported in every snapshot in `sources`. The selector affects its theorem, the Copy link action captures its selection, and all variants remain readable without JavaScript.

## Programs and models of an implementation page

An algorithm page is a named algorithm, with its attribution where the library cites one
(Hessenberg shifted QR (BGS), Hermitian spectral bisection (Shah)). Its implementation pages are its
certified programs. Title a program by what distinguishes it, for example "Exact arithmetic
(BGS I)"; the page shows the algorithm above the title, and `search_aliases` keeps older names
findable. A further algorithm of the same kind is a sibling algorithm page in the same task
group, not a rename.

**One page per instruction listing.** Two library programs share a page when they have the
same listing up to

1. the model hypothesis (the same tree under exact and rounded arithmetic),
2. mechanical lowering by linking (the matrix–vector product replaced by loops over stored
   rows, vector operations replaced by scalar loops), or
3. initialization.

They get separate pages when the steps, the primitives assumed, or the inputs and outputs
differ, as for the two shifted QR programs. Present the general start in the listing. When the
certificate of a model starts from zero only, say so inside that model's block and list the
general-start certificate under "Not yet presented".

**Every non-placeholder page declares its models** in the header. Pages using
structured implementation theorems place the selector in the theorem. Pages using
page-wide model blocks place the generated selector first in a `## Model of arithmetic`
section, directly after `## Algorithm`:

```yaml
arithmetic_models:
- id: exact
  arithmetic: exact
  program: blas-matvec
- id: stored-scalar
  arithmetic: standard
  program: stored-scalar
```

```markdown
## Model of arithmetic

{{ generated:arithmetic-model-selector }}
```

With several models this is a selector; with one it is a plain line in the same place. Under it
the page links the definitions of the models and the other programs of the algorithm.

**Names come from one vocabulary**, in `models.py`, shared with the badges and the search
filters. `arithmetic` is `exact` (Exact arithmetic), `standard` (Standard rounding) or
`relative-error`. `program` says what the program is built from and is given only where it
tells the models of that page apart: `blas-matvec`, `relative-blas-matvec`,
`relative-blas`, `stored-scalar`, `any-small-block`, `bgs-iii-small-block`. Use the same
`id` for the same model on every page (`exact`, `standard`, `stored-scalar`), since `?model=<id>`
selects a model and is carried along links between algorithm pages. A retired id listed under a model's `aliases` keeps selecting that model;
an unknown id selects the first model. A written `title` instead
of `arithmetic` is only for a model that the vocabulary does not describe; add a vocabulary
entry when a second page needs it.

**Offer a model only when the library has a reviewed statement** for that program in that
model. Everything else goes once under `## Not yet presented`.

**Order for page-wide selectors**: Algorithm (the listing, independent of the model), Model of arithmetic,
Operations and Storage, Accuracy, Not yet presented. Put what holds for every model outside
model blocks. Put what differs inside:

```markdown
::: model exact
Exact assumptions and source-backed statement blocks go here.
::: end-model

::: model stored-scalar
Name the Lean program, say how it differs from the listing, then state its theorem.
::: end-model
```

A model can have several blocks, for example one under Model of arithmetic for its assumptions
and one under Accuracy. With several models every model needs at least one block; with one
model no block is needed. The blocks accept the same theorem/definition blocks and generated
sections as the rest of the page. Opening a statement fragment without an explicit model selects
its model and expands its containing disclosures. Without JavaScript, all model blocks remain
readable with model headings.

Declaring a model does not establish its contracts. Keep the statement's actual input,
arithmetic and execution-to-analysis assumptions in its explanation and Lean details.

## Rendering and rebuilding

Install `python3 -m pip install -r explore/requirements.txt` from the website root.
The regular `explore/build.py` CLI builds the reference data and then these pages.
It fills CG implementation pages automatically when matching published sources
contain the new core. GitHub source links use the extraction's commit and verified
source fingerprints. Use the optional `--core-src /path/to/NLAlib` to preview a
newer working core; unpublished file bytes remain explicitly labeled.

To re-render Markdown without repeating extraction or the source build:

```sh
python3 explore/content_pages.py --site _site/explore
```

Source metadata stays in `api/v1/`; `editorial-pages.json` records the Markdown
identities, relationships, paths, statuses, and content fingerprints. Editorial
pages also enter the same search index as the library statements.

## Sections and statement links

Set `sections_collapsed: true` in a page header to start all of its sections and task groups
collapsed. Other pages keep their existing defaults. Task pages with several groups set it, so
a reader first sees the list of groups; a task with a single group leaves it open.

A group's `summary` is shown directly under its title, inside the disclosure's label, so it
stays visible while the group is collapsed and is read with the title by a screen reader. Keep
it to one short paragraph without links: links are removed there, and a summary of several
paragraphs is shown in the group body instead. Opening a link to `#group-<id>` or to a section
expands it.

Second-level headings become collapsible sections. Mathematical background,
Appears under these tasks, Family, and Broader topics start collapsed; the other sections start expanded. Empty generated sections are omitted. Put
Implementations near the top of a method page, before its detailed analysis.
Every theorem and definition has a Copy link action alongside its Lean/source details. Source-backed statement anchors
use their result/declaration identity; set `id=your-stable-anchor` to choose one.
Implementation links to arithmetic-specific statements preserve the selected model.
Opening a statement link expands its containing sections.

## Curated implementation guides

Use `source_guides: [docs/algorithms/Conjugate-Gradient.md]` in a family or method
header and `{{ generated:source-guides }}` in its body. Available guides appear in
a closed disclosure and retain their own Library pages, source Markdown, and
fingerprints. An older source snapshot may not yet contain a guide; it is omitted
until available. Dirty source guides never acquire a GitHub URL under a base SHA.

## Reviewing organization

Run `python3 explore/audit_organization.py --site /path/to/built/explore` to check
task reachability and source selectors. Add `--report explore/docs/design/organization-audit.md`
to refresh the per-page review inventory. This complements relationship validation;
it does not prove the equivalence of editorial prose and Lean statements.

For a complete named-mathematics inventory, run:

```sh
python3 explore/audit_math.py --site /path/to/built/explore \
  --source /path/to/matching/NLAlib --extraction /path/to/explore-data.json \
  --baseline /path/to/previous-extraction.json \
  --published-baseline _site/explore \
  --renames /path/to/matching/NLAlib/docs/renames \
  --report explore/docs/design/mathematical-coverage-audit.md
```

This checks every source module and fingerprint, public declaration record,
`Result:` ID, rendered theorem signature, and tagged method placement. Baseline
comparisons require explicit rename mappings for removed declarations and report
changed signatures. A result selector with no generated results slot does not count
as a visible placement. Unplaced named results or methods fail the audit.

## Shared theorem files

Authored theorems live individually under [`statements/`](statements/README.md).
Place a standalone `{{ statement:cg-chebyshev-bound }}` in any page to include that
statement. Its text, Lean evidence link, and permanent editor identity are shared;
the connecting exposition remains in the containing page. Existing inline blocks
are supported for compatibility, including explanatory definitions.
