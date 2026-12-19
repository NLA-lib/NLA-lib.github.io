---
uid: 1ff7dad6-8f30-56f4-9dbc-fd7d1b049af1
kind: implementation
id: classical
algorithm: gram-schmidt
title: Classical Gram–Schmidt (CGS)
summary: Store Q and the upper triangle of R using classical projections, with checked rounded execution and componentwise backward error.
status: ready
sections_collapsed: true
order: 7
implementation_declarations:
- NLAlib.Ops.Examples.cgsRoutine
- NLAlib.Ops.Examples.cgs
- NLAlib.Ops.Examples.cgsCol
- NLAlib.Ops.Examples.cgsDots
- NLAlib.Ops.Examples.cgsProj
arithmetic_models:
- id: relative
  analyses: [gram-schmidt/bounds]
  guarantees: >-
    Negation is exact after decoding. At admitted vector lengths, dot, AXPY, norm and division by a scalar satisfy their supplied level-one error bounds. Copy preserves each word.
  arithmetic: relative-error
  program: relative-blas
- id: standard
  analyses: [gram-schmidt/bounds]
  guarantees: >-
    Scalar results satisfy $|\widehat t-t|\le u|t|$ with unit roundoff $u$. Negation is exact. Vector operations use the scalar kernels with sequential or pairwise summation selected for the certificate.
  arithmetic: standard
  program: stored-scalar
search_aliases:
- CGS
- classical QR
---

::: implementation
schema: implementation/v1
id: cgs-columns
label: Main theorem
title: Classical Gram–Schmidt column factors
procedure:
  input:
  - name: $\mathbf{A}$
    type: Column-major real $n\times p$ matrix
  - name: $\mathbf{Q},\mathbf{R}$ buffers
    type: Separate live destinations for the basis and coefficient matrix
  output:
  - name: $\mathbf{Q}$
    type: Stored Gram–Schmidt columns of length $n$
  - name: $\mathbf{R}$
    type: Upper-triangular coefficients
    details: The lower triangle retains its incoming words.
  algorithm: |-
    ```text
    allocate scalar t and length-n work vector v
    for j = 0,...,p-1:
        for i = 0,...,j-1:
            R[i,j] = dot(Q[:,i], A[:,j])
        v = copy(A[:,j])
        for i = 0,...,j-1:
            t = -R[i,j]
            v = axpy(t, Q[:,i], v)
        R[j,j] = nrm2(v)
        v = divide_by_scalar(R[j,j], v)
        Q[:,j] = copy(v)
    release scratch
    ```
  algorithm_sources:
  - decl:NLAlib.Ops.Examples.cgsRoutine
work:
  operations:
  - name: Projection dots and updates
    count: $p(p-1)/2$ each
    guarantee: Each projection uses a dot product, negation and vector update in the outer algorithm.
  - name: Copies, norms and divisions
    count: $2p$ vector copies, $p$ norms, $p$ vector divisions
    guarantee: Copies and divisions operate on length-$n$ vectors. A scalar linking theorem expands its chosen kernel.
models:
  relative:
    contract:
      model_note: The primitive interface is [Level 1 BLAS](/explore/operation-models/level-one-blas/). This theorem
        accepts caller-supplied vector error coefficients; the library’s sequential and pairwise guarantees specify particular
        coefficients.
    work:
      cost: Column $j$, indexed from zero, makes $j$ dots, negations and updates, two copies, one norm and one division.
        Model weights price these primitive calls.
    space:
      storage:
      - name: Vector and scalar cells
        count: $n+1$ plus primitive workspace
        details: One work vector and one scalar are scoped. The caller supplies the input, basis and triangular-coefficient
          buffers.
    evidence:
      cost_sources:
      - decl:NLAlib.Ops.Examples.staticCost_cgs
      - decl:NLAlib.Ops.Examples.staticPeak_cgs_le
    result:
      assumptions: Assume relative scalar and level-one contracts at the admitted lengths, valid separated buffers and
        nonnegative update and scaling error coefficients. For the error bound require $\widehat r_{jj}\ne0$.
      accuracy: Column $j$ satisfies the computed-column recurrence. Componentwise reconstruction error is bounded by
        $((1+e_{\rm scal})(1+e_{\rm axpy})^j-1)(|a_{\ell j}|+\sum_{i<j}|\widehat r_{ij}\widehat q_{\ell i}|)$.
      sources:
      - decl:NLAlib.Ops.Examples.runs_cgs_rounded
      - decl:NLAlib.Ops.Examples.CgsOut.backward
  standard:
    contract:
      model_note: The linked reductions execute in [adversarial relative real scalar arithmetic](/explore/operation-models/real-scalar/#rounded-real).
        The summation order determines the dot-product bound; the pairwise proof also needs its depth condition.
    work:
      cost: Each linking theorem charges its expanded scalar loops and reduction scratch. The primitive-call ledger records
        the unlinked program.
    space:
      storage:
      - name: Outer work buffers
        count: $n+1$ real cells
        details: Add the scratch of the selected scalar kernel implementation. The linked tree and sequential kernels
          have distinct reduction workspaces.
    evidence:
      cost_sources:
      - decl:NLAlib.Ops.Examples.runs_cgs_link_seq
      - decl:NLAlib.Ops.Examples.runs_cgs_link_pairwise
      - decl:NLAlib.Ops.Examples.cgsPeak
    result:
      assumptions: Use the sequentially linked scalar implementation or the pairwise reduction under its reduction-depth
        hypothesis. Impose the scalar profile and live separated capacities; the column bound requires a nonzero decoded
        diagonal.
      accuracy: The componentwise multiplier on $|a_{\ell j}|+\sum_{i<j}|\widehat r_{ij}\widehat q_{\ell i}|$ is $(1+u)^{2j+1}-1$.
        This is a backward bound relative to the input and computed products.
      sources:
      - decl:NLAlib.Ops.Examples.CgsOut.backward_std
::: end-implementation

## @background

{{ generated:mathematical-method }}

## @procedure

The input is a real $n\times p$ matrix $\mathbf{A}$ stored by columns. The caller supplies separate buffers for $\mathbf{A}$, the $np$-cell output $\mathbf{Q}$, and the $p^2$-cell updated block $\mathbf{R}$, with sufficient live capacity. Only the upper triangle of $\mathbf{R}$ is written; its lower triangle retains its incoming values. Interpret that upper triangle as the triangular factor, or initialize the lower triangle to zero before using the entire stored block as a matrix.

Every coefficient uses the original input column before any subtraction. This is the classical order. The source's `scal` primitive divides by its scalar operand. There is no zero-residual guard; the execution contract permits the machine's total arithmetic at zero, while the backward-error conclusion below requires a nonzero decoded diagonal for the column in question.

{{ generated:implementation-source }}

## @contract

{{ generated:arithmetic-model-selector }}

::: model relative
Scalar operations satisfy `IsScalar`, negation is exact after decoding, and the level-one operations satisfy `IsBlas1` at caller-supplied error coefficients. The length $n$ must be admitted by those contracts. The execution theorem is conditional on these primitive contracts; it does not certify a particular hardware BLAS. Zero error coefficients specialize these relations to exact arithmetic, without adding a rank-deficiency guard to the program.
::: end-model

::: model standard
The same tree is mechanically linked to scalar kernels with sequential or pairwise summation. The scalar machine satisfies `StdModel u dec M`, with $u\ge0$, including exact decoded negation. The pairwise theorem additionally requires $\lceil\log_2 n\rceil<k$, where $k$ is its chosen reduction-depth parameter. These are relative-error laws without overflow or underflow guarantees.

::: theorem decl:NLAlib.Ops.Examples.runs_cgs_link_seq name="Sequential scalar execution"
Under the standard scalar model and the live, separated operand and capacity hypotheses, sequentially linked CGS satisfies the computed-column contract within the explicitly expanded scalar count and workspace bounds.
:::

::: theorem decl:NLAlib.Ops.Examples.runs_cgs_link_pairwise name="Pairwise scalar execution"
With the additional reduction-depth condition, pairwise linking gives the same computed-column contract at its profile's error constants, with its own scalar count and reduction workspace.
:::
::: end-model

## @resources

::: theorem decl:NLAlib.Ops.Examples.staticCost_cgs name="Primitive-call counts"
Column $j$ makes $j$ dots, $j$ scalar negations, $j$ vector updates, two vector copies, one norm and one vector division. Thus there are $p(p-1)/2$ dots and updates, $2p$ vector copies, $p$ norms and $p$ vector divisions. The exact static count is `cgsCount n p`. These are primitive calls; the scalar-linked theorems expand their costs.
:::

::: theorem decl:NLAlib.Ops.Examples.staticPeak_cgs_le name="Workspace"
The program allocates $n+1$ scratch cells, plus the largest workspace required by a called primitive, as specified by `cgsPeak`. The caller's input and output blocks are separate from this scratch. With linear-cost length-$n$ primitives, the numerical work for positive dimensions is $O(np^2)$.
:::

## @results

::: theorem decl:NLAlib.Ops.Examples.runs_cgs_rounded name="Stored execution contract"
Under the scalar and level-one contracts, admitted dimensions, live separate buffers, readable input and R blocks, and writable output capacities, CGS satisfies `CgsFactored`: its stored upper-triangular coefficients and Q columns obey the rounded column recurrence, with the stated primitive-call and workspace bounds. Only Q and R are written.
:::

::: model relative
::: theorem decl:NLAlib.Ops.Examples.CgsOut.backward name="Componentwise backward error"
For a computed column $j$ with decoded $\widehat r_{jj}\ne0$, and nonnegative update and scaling error constants,
$$
\left|a_{\ell j}-\sum_{i=0}^{j}\widehat r_{ij}\widehat q_{\ell i}\right|
\le \bigl((1+\varepsilon_{\mathrm{scal}})(1+\varepsilon_{\mathrm{axpy}})^j-1\bigr)
\left(|a_{\ell j}|+\sum_{i<j}|\widehat r_{ij}\widehat q_{\ell i}|\right)
$$
for every row $\ell<n$. All entries in this statement are decoded real values. The triangular sum ignores the untouched lower triangle of the R buffer.
:::
::: end-model

::: model standard
::: theorem decl:NLAlib.Ops.Examples.CgsOut.backward_std name="Backward error after scalar linking"
For either scalar reduction profile, each column with decoded $\widehat r_{jj}\ne0$ satisfies
$$
\left|a_{\ell j}-\sum_{i=0}^{j}\widehat r_{ij}\widehat q_{\ell i}\right|
\le \bigl((1+u)^{2j+1}-1\bigr)
\left(|a_{\ell j}|+\sum_{i<j}|\widehat r_{ij}\widehat q_{\ell i}|\right)
$$
for every row $\ell<n$. All entries are decoded real values. The bound is relative to the input column and the computed off-diagonal products, rather than an input-only norm bound. The triangular sum ignores the untouched lower triangle of the R buffer.
:::
::: end-model

## @coverage

The cited source does not establish a bound on $|\widehat{\mathbf{Q}}||\widehat{\mathbf{R}}|$ solely in terms of $\mathbf{A}$, or a condition-number-dependent loss-of-orthogonality theorem for this CGS run. The basis-only MGS endpoint and the guarded two-pass extension have different outputs and handling of dependent columns.
