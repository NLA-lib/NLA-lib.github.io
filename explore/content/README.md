# Editing the explorer

See the [page lifecycle specification](../docs/design/page-lifecycle.md) for the proposed shared layout and update process. The syntax below applies today.

These Markdown files are the editable source of the new explorer. The old topic
navigation is replaced. HTML, relationship lists, theorem signatures, and the full
Library reference are generated at build time.

Start with `tasks/eigenvalues.md` for task-specific organization,
`algorithms/lanczos/index.md` for a shared algorithm, or
`theory/matrix-polynomials.md` for a theory page belonging to two subjects.
`algorithms/conjugate-gradient/analyses/exact.md` shows editable theorem prose backed by
extracted Lean statements.

## Mathematical analyses

Start with [Exact CG](algorithms/conjugate-gradient/analyses/exact.md).
Give each analysis a unique UID, `kind: analysis`, a parent `algorithm`, an
`id` scoped to that parent, a title, a one-line summary and an order.
Use `algorithms/<algorithm>/analyses/<id>.md`. The algorithm overview puts
`{{ generated:analyses }}` under Mathematical analyses after Implementations.

Describe the mathematical object, assumptions and implications. Import shared
statements using `{{ statement:<id> }}`. For background, list global topic IDs
in `theory` and use `{{ generated:theory }}`. For an analysis that uses another
analysis, list qualified IDs in `analysis_dependencies` and render them with
`{{ generated:analysis-dependencies }}`. Dependencies may cross algorithms. Use
`{{ generated:analysis-dependents }}` to show the reverse links. For example,
the [Lanczos analysis](algorithms/lanczos/analyses/exact.md) leads to CG,
quadrature and matrix functions. List the dependency only on the consuming
page. Keep theorem assumptions explicit in each application.

On each applicable implementation model, set e.g.
`analyses: [conjugate-gradient/perturbed]` in `arithmetic_models`.
State the actual correspondence, parameter bounds and Lean sources in the
model's result. The renderer adds links there and generates the reverse links
under `{{ generated:analysis-applications }}` on the analysis page. A reverse
link selects that model. Empty application sections disappear. Keep direct
program guarantees on the implementation even when it links to an analysis.

## Choosing where a guarantee belongs

A canonical URL is a stable navigation identity. It does not establish that its subject is
a canonical mathematical algorithm. Only genuinely canonical mathematical methods get
a separate exact-arithmetic analysis. CG's mathematical iterate is an
example: implementation recurrences link to that analysis through correspondence results.
PCG has its own mathematical hypotheses and analysis. Put guarantees for the
mathematical method on its analysis page, including probability bounds for
randomized methods and numerical bounds for specified recurrence models.
Shah’s EIGH illustrates the distinction. Its shared analysis covers the machine
assumptions and precision bounds. Each implementation explains how its program
supplies the parameters and what the actual execution guarantees.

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
Write operation-count bounds as explicit formulas in the relevant sizes and named caps
when available. Use $\le$ for upper bounds and a bare expression for an exact count,
including $0$ for unused operations.

## Coverage and presentation are separate reviews

When adding a method or moving a guarantee, update its entry in [the coverage
review](coverage.md). Link the algorithm overview once and describe what its
strongest displayed results establish. Place the entry under dedicated analyses
when present, otherwise under overview results, implementation results or
outlines, in that order. Distinguish exact output identities from error bounds.
The content tests check the method list and which methods have analysis pages.

The [map](map.md) derives locations from the selected library snapshot and
rendered references. A selector with no results section cannot make a result
visible. Check the map against the review after rebuilding, especially when
implementations depend on certificates.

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

The [reference pages and review procedure](../docs/design/implementation-presentation-audit.md) cover model choices, sampled algorithms and shared numerical analyses. Keep it separate from the [coverage report](../docs/design/mathematical-coverage-audit.md).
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

## Mathematical analyses

{{ generated:analyses }}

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

Name a mathematical page for the procedure its implementations share. Use the task page to group related methods. For example, the Eigenvalues task groups Hermitian spectral bisection and complex Schur decomposition by spectral subdivision under spectral divide-and-conquer. Each method page explains one split and how the smaller solutions give the requested factorization.

Nest a paper’s routine under the method it implements. Put the routine name and attribution in its title, and use a recognizable slug such as `shah-eigh` or `colbrook-schur`. Describe its kernel choices, parameters, stopping rules, and proved guarantees there. A different pivot rule or sign kernel can be described within the method page or its implementations. Give a variant its own mathematical page when it has a distinct mathematical procedure with a specification or analysis to present independently. Preserve established names as search aliases.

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

Name reusable components independently of the solvers that call them. The [Newton iteration for the matrix sign](algorithms/matrix-sign-newton/index.md) and [Newton–Schulz iteration for the matrix sign](algorithms/matrix-sign-newton-schulz/index.md) have general method pages. Put `uses` on the implementation page when the component is a choice made by that particular solver. Cite the paper in the statement of a paper-specific guarantee.

## Relationships and generated metadata

Use **real scalar arithmetic** for a model whose scalar operations act on real values. Include the domain in model names, selector labels and links, including extensions such as **real scalar arithmetic with indices**. Reserve unqualified **scalar arithmetic** for statements that apply across scalar domains.

The Operation models page gives every registered library interface one card. Guarantee variants share that card and link to their contracts and Lean definitions.
`{{ generated:operation-models }}` follows the groups and order in NLAlib’s `docs/ops-models.toml`.
Choose a catalog tier by a reusable mathematical capability, such as matrix products or direct factorizations. A routine that combines operations from several families describes that combination and any extra assumptions on its own page.
The complete model registry remains available at `api/v1/operation-models.json`.
For a result certified by an existing Lean `Ops.Algorithm`, set `certified_model` inside that result’s model variant. Supply the registry `profile` ID and the qualified Lean `algorithm` declaration. The Explorer checks the certificate’s result type, its registered model and its connection to the cited routine. A result about finite storage or an abstract oracle can have different assumptions on the same page. Describe a contract specialization or a composition of models in `model_note` when the theorem is generic over the interpreter.

Implementation-specific models and their contracts appear on the implementation page. A program with a closed library
signature can cite a compiled runner that uses the profile’s interpreter and resource
model. Cite a separate numerical theorem for each schedule that has one.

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

## Structured implementations and results

Start with the actual program, its models and evidence. Write a fresh
`::: implementation` block closed by `::: end-implementation`. Put
`schema: implementation/v1` first. Keep `id`, `label`, `title` and `models`
at the root. Use the following groups both at the root for shared facts
and under each model for its additions. Omit empty groups.

| Group | Fields |
| --- | --- |
| `contract` | `model_note`, `model_definition`, `certified_model`, `operation_guarantees` |
| `procedure` | `input`, `output`, `computed_parameters`, `initialization`, `algorithm`, `algorithm_sources` |
| `work` | `cost`, `resource_bounds`, `operation_measure`, `operations`, `other_work`, `flop_bound`, `work_breakdown_note` |
| `space` | `peak_memory`, `peak_by_format`, `storage`, `memory`, `memory_notes` |
| `evidence` | `cost_sources` for both work and space |
| `result` | `assumptions`, `parameter_definitions`, `accuracy`, `finite_execution`, `precision_bound`, `precision_conditions`, `sources`, `corollary` |

The primary procedure covers all declared models. Use `label: Main theorem`
and a title for a proved main result. For a program with only cost evidence
omit the label and result fields. Keep passes, product counts, draws and
arithmetic separate. Use `space.storage` rows with `name`, `count` and
`details` for scratch and output entries. See [LSQR](algorithms/lsqr/implementations/batched.md)
and [Shah EIGH](algorithms/hermitian-spectral-bisection/implementations/shah-eigh.md).

For a planned variant use `status: placeholder` with a short explanation.
When a ready sibling covers it, put the sibling ID in `superseded_by`.
The old route redirects when the successor is available in the pinned library.
A genuinely different planned variant retains its own listing.

A width-one link to the batched oracle can preserve a routine's mathematical
specification. Publish its bounds on the same model when a Lean bridge
establishes that correspondence. Use `work.resource_bounds` with named
`count` and `guarantee` rows for the upper bounds. Retain primitive counts
in `operations` and `other_work` for the derivation. Cite the linked
implementation, correctness and cost results in their respective groups.
Gate additional evidence and bounds with `if_declaration` so a snapshot
without the link can still show the original analysis. Never transfer
a pass count to another initializer solely by matching the recurrence.

### Connecting a model to shared results

List the directly relevant analyses on each arithmetic model. The viewer
includes the full set of statements and hypotheses from each listed page
under **Mathematical analyses**. Adding or editing a result on that page
updates all linked implementations on the next build. Dependencies and
backlinks stay on the analysis page. Keep the general bound in one place.

```yaml
- id: exact
  arithmetic: exact
  analyses: [conjugate-gradient/exact]
  analysis_bindings:
    conjugate-gradient/exact:
      source: decl:NLAlib.Krylov.CG.HSCG.Carried.runs_solve
      application: >-
        Use the exact iterate at $m=\min(k,g)$, where $k$ is the cap
        and $g$ is the grade of the initial residual.
```

An analysis without a binding appears as related theory. Add a binding
when the implementation theorem identifies the relevant object or
specializes the analysis. Cite a theorem already present in the common
or selected model's result sources or finite execution evidence. The build
checks the reference, its kind and its admission status. Review the
substitution and hypotheses against the Lean statements. The renderer
cannot establish that each conclusion applies to every input.

Keep implementation-specific conclusions in the result. For example,
ordinary rounded CG gives the energy bound with the actual error allowance.
The stored scalar model also gives a true-residual guarantee under stronger
conditions. Record those constants, conditions and proofs alongside the
program. A supplementary statement restricted to one model can use
`## @analysis [stored-scalar] Stored scalar error bound` to follow the
model picker while retaining the section's original link.

### Procedure and interpretation

Place model-specific setup in `procedure.initialization`. It appears before
the shared pseudocode. If the input changes across models, specify the
complete input in each model and omit the common input. The viewer appends
model-specific fields to shared ones. Use `operation_measure: instructions`
with one row in instruction units for a single instruction bound.

After the primary record use optional named Markdown sections. The renderer
owns their labels and preserves published fragment links. Supported headings
are `## @procedure`, `## @contract`, `## @resources`, `## @results`,
`## @precision`, `## @definitions`, `## @guide`, `## @coverage` and
`## @background`. Use `## @analysis <title>` for additional analysis and
`## @variant <title>` for one secondary procedure with its own models.
Never duplicate a top-level viewer heading. Keep prose outside the records
in Markdown. YAML formatting inside a record is generated.

Run from `explore/` to preview a deterministic reconstruction. Use
`--write` after reviewing the diff. The command formats fields and checks
their ownership. The site build checks the resolved mathematical evidence.

```sh
python3 refresh_implementation.py content/algorithms/lsqr/implementations/batched.md
```

Use `input` for caller-supplied data and controls. Give values chosen by the program in an optional `computed_parameters` table using the same named entries as inputs. Put parameters used only to state a guarantee in the result. Express the primary cost in terms of exposed dimensions and controls, with prices from the selected model. Substitute a theorem’s recommended schedule only in the corresponding specialization. A wrapper that chooses its own caps gives their formulas in terms of its public inputs.

### When a result qualifies as the Main theorem

Choose the strongest proved conclusion a caller can use about the displayed routine in the selected model. Apply the following checks to each model separately.

1. **Identify the run.** Cite the program for the pseudocode and the Lean declaration or declarations that connect its execution to the claimed conclusion. If the proof uses an abstract recurrence, a kernel contract or a linked implementation, identify the correspondence theorem or state the contract as a hypothesis.
2. **Match the promise to the proof.** State what the caller supplies, how parameters are chosen, and exactly what follows about the returned objects. Preserve conditions such as successful execution or checker acceptance in the headline itself. A claim that a randomized routine succeeds with probability at least $1-p$ needs a bound for the returned answer under the original draw law, including failure exits.
3. **Account for work and memory at those parameters.** Cite the evidence for each displayed bound and give its units and scope. Several Lean declarations can support the block when they apply to the same program, model and parameter choices. If only scratch is bounded, label the row “Peak scratch” and identify the missing caller storage. Apply the same rule to a partial work bound.

A model with only a resource theorem can headline that resource bound. Give it a title that states what was proved. For example, on the [Colbrook implementation](algorithms/complex-schur-spectral-subdivision/implementations/colbrook-schur.md), the dense model has an accuracy guarantee under its kernel contracts. The linked scalar model can headline its proved work and storage. Promoting the same accuracy claim there also requires accuracy contracts for the linked multiplication, QR and solve routines.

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

The visible statement must stand on its own. Introduce each nonstandard symbol before its first use in the selected model. Give derived caps, tolerances and logarithmic factors by formula and identify which are chosen by the caller. State the run covered, the norm, the probability event and the output scaling where applicable. A cost section can be linked or read independently: repeat a short definition beside its first bound, or substitute it out. Reserve disclosures for derivations and longer schedules.

Write the hypotheses and conclusion as a short paper theorem. Put the first two steps in `assumptions` and the conclusion in `accuracy`. Define the parameters and state the numerical hypotheses before the conclusion. Put long schedules in `parameter_definitions`, which renders inside the statement. Give a derived result its own card following the theorem. A `corollary` supplies its own `title`, `statement` and Lean `source`. Keep the model and snapshot conditions with the corollary. Use the mathematical title as the result heading, with the result kind above it. On the implementation page, Algorithm, Costs and Results are peer sections. Put inputs, outputs and pseudocode under Algorithm. Operation model shows the selector and the selected model’s summary. Under Costs, show Total work and Peak memory as visible headlines. Put their details in separate Breakdown disclosures. Qualify a stage-specific peak with the stage name. Results holds the main theorem and any corollaries as separate cards. Each card gives its hypotheses, conclusion and evidence. The operation-model selector applies across the three sections. The parameters here must be the ones used in Algorithm and Costs.

The model, algorithm, costs and results have fixed headings. See the [implementation page design](../../design/implementation-pages.md) for the model selector and hierarchical work bounds. Algorithm is a single section. Group Input and Output together, then show Pseudocode in reading order. For a registered library model, link its summary to the model page. For a custom model, put its imports, operations, guarantees, accuracy parameters and prices in a local model definition. Use `guarantees` on an arithmetic model for contracts shared across its results. Use a model variant’s `operation_guarantees` for a contract specific to one execution profile. A named model must provide per-operation contracts, an explicit model guarantee, or a standard arithmetic profile. Cover every base operation in both the work breakdown and the linked or local model definition. List a primitive that the program never calls with a zero count and `unused: true`, and keep its contract visible. A composite routine expands to the primitives of the selected model. Set `operation_signature` on models using the registered Ops families to validate coverage, and use `use_group_bound: true` when only a joint bound on the group is available. Put a model-specific `contract` on each primitive in the cost tree, including any exactness, accuracy, range or sampling assumptions. Introduce each input and returned object, with its shape, before the first bound that uses it. Identify any auxiliary object whose existence the bound guarantees. Use `contract: true` when the existing guarantee is the primitive contract. Parent and child operations keep the same order in both views.

### Related implementations

Publish an implementation page only for an Ops program at the displayed input and output interface. The work and peak memory bounds cover the full call in the selected model. Keep mathematical drivers and accuracy wrappers outside the implementation listing until their full interface has resource evidence. Use optional named groups in the algorithm’s implementation list, ordered by the distinction a reader needs to choose a program. Each implementation page ends with links to its siblings, with members of its group first. Compatible models carry over when following a link.

Use `requires_certificate` to include a page only in snapshots that contain its named Lean theorem. Use `requires_program` on a model to identify the corresponding `Ops.Program` or `Ops.AdaptiveProgram` declaration. For a library call check, cite the checker for that program type. An adaptive runtime bound includes each search and its stopping test.

```yaml
implementation_groups:
- title: Shah’s EIGH
  implementations: [shah-eigh]
```

### Costs

Use the [library cost convention](https://github.com/NLA-lib/NLAlib/blob/main/docs/contributing/programs.md#reporting-the-cost-of-a-routine). Identify the selected Ops program, its primitive signature and any link table. State model-wide prices once in Operation model. Put primitive behavior, accuracy and sampling contracts in the linked or local model definition.

**Total work.** Keep the headline visible and use a single whole-program big-O bound in ops when the model has a common work unit. Express it in the displayed input dimensions and requests. Substitute parameters the program computes internally. A supplied kernel price or an independently supplied cap can appear in the headline. Absorb parameter arithmetic only when its work is bounded in the selected model. Include all executed phases, including preprocessing, parameter selection, and output conversion. Use an exact formula when it is the clearest statement, and put long bounds and their derivations in `work_breakdown_note`. Cite the work theorem and any bound needed to eliminate an internal parameter. When replacing a program or its arithmetic model, recheck both headlines against that entry point. Distinguish a static bound that prices every slot at maximum order from a run bound proved by summing the sizes actually visited. If only a phase has a closed bound, label that phase and state what is known for the whole program. For an automatic driver, cite the theorem that combines the measured setup and output work with the solver at its computed dimensions. Give the request-dependent bounds on those dimensions in the breakdown. When that theorem lands in different snapshots for different operation models, select the headline, its derivation and its source for each model using that model’s declaration.

**Oracle work.** Preserve oracle calls as counts when the oracle has an abstract price. For a matvec model, show operator calls plus other work. Give each surviving oracle its own count, including adjoint or preconditioner calls. Mark query rows with `oracle` and document how `other_work` is priced. Keep unlike units separate whenever the model supplies no common work unit.

**Breakdown.** Start collapsed below Total work. Reuse the same primitive families, names, and order as Operation contracts for the selected model. For dense stored programs, list surviving matrix kernels first, then parameter arithmetic if present, scalar arithmetic and words, sampling, indices, comparisons, and bookkeeping. Give each primitive a visible whole-run count or count bound. Use `$\le$` for upper bounds and a bare number or formula for an exact count, including zero for an unused operation. Name and define any joint budget inherited by several operations. Count a joint budget once. Give matrix-call dimensions in `calls.shape` and the multiplicity in `calls.multiplicity`. When call sizes vary, use one row per primitive. Define its shape multiplicity in the disclosure and write its summed price in `calls.aggregate_work`. For QR, if $c_{m,n}$ calls have shape $m\times n$, the contribution is $\sum_{m,n}c_{m,n}T_{\rm QR}(m,n)$ ops. A run-level count bound does not imply that many calls at every size. Keep any further per-level estimate in the derivation.

**Work per call.** A primitive disclosure gives just its price in the headline's work unit. A unit-price addition, draw, or bookkeeping instruction displays `1 op`. Use `work_per_call` for a separately priced primitive and `calls.price` for a supplied kernel. Define its price and dimensions at the generic call interface. Place real-flop accounting in a separate `flop_bound` when the count is supported, and specify which operations it counts. A linked kernel belongs to the primitive families that execute its body. Sum surviving kernel prices over the actual call shapes, using the level partition or another proved constraint when available.

Mark a primitive **unused** when a Lean result for the selected, fully linked program excludes it. Cite that result in `cost_sources`. A structural check covers calls in every branch and loop body. For an adaptive program, `AdaptiveProgram.count_eq_zero_of_allOps` turns a successful check into a zero count at each call shape on every returned run. Bookkeeping and queries require their own evidence. Operations outside the instruction signature do not need cost rows.

Set one `total: true` row with `unit: ops` for summed work. Identify each primitive with its registered `primitive` id wherever the catalog contains it. The weighted-work table uses `operation_measure: work` with `charge: kernel` for priced kernel rows and `charge: instructions` for instruction groups. An implementation's breakdown uses the same operation tree as its contracts.

### Memory

Keep **Peak memory** visible when the theorem supplies a total. Start its Breakdown collapsed. Set `peak_memory` to the bound including its units. For a stage-specific peak, supply `during` and `bound` so the stage is visible on the collapsed row. Expand it into resident buffers and peak scratch, or use `peak_by_format` for one child row per storage type, with its contents and peak live amount in words or bytes. Count caller-owned buffers once, add simultaneously live scratch, and state any assumption on caller-supplied capacity. If an abstract kernel supplies only a workspace bound in bytes, give it a row and count the active call once. Charge scratch in a linked kernel to its actual word format. A short `memory_notes` sentence can give a combined byte bound and define word widths. Where only part of the footprint is known, give its scope explicitly.

### Authoring skeleton

Replace the placeholders with the selected program's objects and bounds. Share fields only when they describe every displayed model. Model-specific fields add to the shared content. Repeat the dense-kernel row once per abstract kernel, and the storage row once per format.

```yaml
schema: implementation/v1
id: <stable-anchor>
label: Main theorem
title: <mathematical conclusion>
procedure:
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
    procedure:
      algorithm: |
        **Linked operations**

        - <operation in pseudocode> → <concrete routine>
      algorithm_sources: [decl:<link-table>, decl:<implementing-routine>]
    work:
      work_breakdown_note: <explicit bound, derivation, and definitions for component counts>
      operation_measure: work
      operations:
      - name: Total work
        total: true
        count: <whole-program work in terms of the inputs and supplied model prices>
        unit: ops
        guarantee: <which computations are included and how their costs add>
        operations:
        - name: <abstract kernel>
          charge: kernel
          primitive: matrix-multiply
          calls:
            shape: <operand dimensions>
            multiplicity: <calls at this shape, or count per variable-size node>
            price: <work per call in the selected model>
          count: <whole-algorithm work for this kernel>
          unit: ops
          guarantee: <call shapes, assumed work per call and how the calls sum to this bound>
        - name: Scalar arithmetic
          charge: instructions
          count: <whole-algorithm arithmetic in big O>
          unit: ops
          guarantee: <scope of the arithmetic charge>
          operations:
          - name: <scalar primitive>
            primitive: <registered primitive id>
            count: <whole-program call count or bound>
            contract: <generic behavior or arithmetic guarantee>
            guarantee: <basis for the count>
    space:
      peak_by_format:
      - name: <storage type>
        holds: <contents>
        peak: <peak live bound and units>
    evidence:
      cost_sources: [decl:<resource-theorem>]
    result:
      assumptions: |
        Fix <inputs, dimensions and applicable accuracy and probability requests>.
        Choose <parameters> by <formula or schedule>. Assume <remaining hypotheses>.
      accuracy: <returned objects, conclusion and applicable probability or acceptance condition>
      sources: [decl:<supporting-theorem>]
```

Omit the linked-operations list for an implementation with no replacements. Use only the cost rows applicable to the selected model. Software headlines in `software_data/implementation_theorems.yaml` retain their separate flat input format.

The `models` keys come from the page's `arithmetic_models`. Use `model_note` for a short identification of the signature or implementation beside the selector. When an implementation first appears in a later snapshot, identify its declaration with `requires_program` in the model's front matter. Where a library change affects an individual row or paragraph, `if_declaration` selects its `present` or optional `absent` value from the extraction. Use `finite_execution.source` and `finite_execution.statement` for a finite-execution theorem and its precise hypotheses and conclusion. A list supports several such guarantees in one model. Keep guarantees supported in every snapshot in `sources`. The selector affects its theorem, the Copy link action captures its selection, and all variants remain readable without JavaScript.

Use a natural-language model title in the selector. Name linked kernel algorithms under Algorithm.
For a checked standard scalar model, `library_model` names the Lean `declaration`, the linked
`program` and the positive call `check`. The Library indicator appears when that evidence is
in the snapshot. For a custom model, set `custom_model: true` and describe its extra primitives
or supplied prices in `model_note`. The selector displays a warning icon beside its title.

For an exact batched routine using the library’s dense spectral oracle, put
the qualified Lean definition in both `implementation_declarations` and the
model’s `signature_routine`. The renderer checks the routine type against the
compiled operations, including the extra sampling primitive for Gaussian
starts. State the pricing and assumptions in `operation_guarantees`. Reserve
`custom_model` for a contract that needs additional assumptions or operations.
In the same record put the routine first in `procedure.algorithm_sources`.
Set `contract.certified_model` to the catalog profile and the Lean algorithm.
Set `result.finite_execution` to the matching checked theorem and describe
its admission and backend conditions. The renderer verifies the model
constructors in the compiled result type against `certificate_model` in the
library registry. A sampled profile requires both the tape extension and its
base family. Older snapshots without the algorithm omit its certificate link.

The Explorer adds a theorem to **Cost evidence** when its statement refers
directly to both this algorithm certificate and `Ops.Algorithm.BoundedBy`.
Each snapshot uses its own declaration index. Keep routine-level formulas
and storage lemmas in `evidence.cost_sources`. The renderer suppresses a
duplicate direct citation of an automatically discovered bound.

See the [model audit](../docs/design/routine-operation-model-audit.md).

An analysis that depends on a theorem absent from earlier snapshots can use
`requires_certificate` with its qualified theorem name. Verify that all other
referenced declarations exist in every snapshot with that theorem.

## Programs and models of an implementation page

An algorithm page is a named algorithm, with its attribution where the library cites one
(Hessenberg shifted QR (BGS), Hermitian spectral bisection). Its implementation pages are its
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

**Every ready implementation declares its models** in the header.
The primary record generates the selector. The model IDs must match.

```yaml
arithmetic_models:
- id: exact
  arithmetic: exact
  program: blas-matvec
- id: stored-scalar
  arithmetic: standard
  program: stored-scalar
```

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

Offer a model when the extracted library contains the program and supports its stated contracts. A program may have resource bounds before it has an accuracy theorem.

The implementation viewer orders Operation model, Algorithm, Costs and Results. Additional authored sections can expand on the selected model. Put shared material outside model blocks and model-specific details inside them.

```markdown
::: model exact
Exact assumptions and source-backed statement blocks go here.
::: end-model

::: model stored-scalar
Name the Lean program, say how it differs from the listing, then state its theorem.
::: end-model
```

Use model blocks only for supplementary material. If any are used on a
multi-model page, include at least one for each model. Use `## @contract`
for additional assumptions and `## @results` for supporting theorems. The blocks accept the same theorem/definition blocks and generated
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

Library operation models publish a one- or two-sentence summary, their closed operation and query families, call guarantees, accuracy parameters and work per call in the library registry. Define each accuracy parameter, identify who supplies it, and state how derived coefficients depend on it. Keep routine tolerances and failure probabilities with the routine. A selector referencing a registered model takes its summary from that same entry. List direct model imports explicitly. An import preserves the parent’s operations, contracts and prices. Sharing an operation family alone is insufficient. Each model has a permanent detail page. Document every operation and query with its own guarantee and price. For a rounded operation, give the rounding rule or error bound and the domain on which it holds. Give the price on its own line and the mathematical contract below. Use KaTeX for definitions and bounds, and define every symbolic work function with its arguments and units. Group profiles with the same operations, queries and prices on one interface page. Give each numerical guarantee a distinct selector value and linkable fragment. State the cell type and the decoding separately from the arithmetic law.
