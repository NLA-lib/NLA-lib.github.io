---
uid: de2c07b8-baa8-51a2-9367-3e18260f4814
kind: implementation
id: two-pass-basis-extension
algorithm: gram-schmidt
title: Two-pass classical Gram–Schmidt basis extension
summary: Extend a stored basis by a block, column by column, with two classical passes and threshold deflation.
status: ready
sections_collapsed: true
order: 3
implementation_declarations:
- NLAlib.CGS2.cgs2ExtendRoutine
- NLAlib.CGS2.cgs2Extend
- NLAlib.Krylov.Lanczos.Reorth.cgsPass
arithmetic_models:
- id: exact
  analyses: [gram-schmidt/bounds]
  guarantees: >-
    The dot, AXPY, norm and scaling operations return exact vector or scalar values. The scalar arithmetic and comparisons are exact.
  arithmetic: exact
- id: standard
  analyses: [gram-schmidt/bounds]
  guarantees: >-
    Scalar results satisfy $|\widehat t-t|\le u|t|$ with unit roundoff $u$. Comparisons are exact. Norm estimation and vector updates satisfy the relative-error bounds of the rounded extension model.
  arithmetic: standard
  program: relative-blas
result_ids:
- cgs2-basis-extension
- cgs2-basis-extension-error
- basis-extension-gram-defect
- gram-defect-projector-distance
search_aliases:
- CGS2
- classical Gram–Schmidt with reorthogonalization
- block orthogonalization
- deflation
source_guides:
- docs/algorithms/Block-Golub-Kahan.md
---

This implementation extends a stored basis $\mathbf{Q}$ ($k$ columns of length $n$) by a block $\mathbf{W}$ of $\ell$ columns (the Lean statements name the block width `b`). Each column of the block is reduced twice, by classical Gram–Schmidt passes, against the stored basis followed by the new columns already written. A reduced column whose norm is at most a threshold times the input column norm is dropped: a zero column is stored. It is the orthogonalization scheme the library supplies for block Golub–Kahan bidiagonalization.

::: implementation
schema: implementation/v1
id: block-extension
label: Main theorem
title: Guarded two-pass basis extension
procedure:
  input:
  - name: $\mathbf Q$
    type: Stored $n\times k$ basis
  - name: $\mathbf W$
    type: Writable block of $\ell$ new columns of length $n$
  - name: $\tau$
    type: Deflation threshold
  - name: Output storage
    type: Supplied extension and coefficient buffers
  output:
  - name: $\mathbf W$
    type: Residual columns after both projection passes, stored in place
  - name: Extension block
    type: $\ell$ columns of length $n$
    details: A dropped column occupies its original slot as zeros.
  - name: Coefficients
    type: Stored coefficients from the two passes and normalization
  algorithm: |-
    1. For each new column $j=0,\ldots,\ell-1$, save its original norm $s$ and zero the extension rows of its coefficient column. Use the $k+j$ old and previously processed basis columns, including zero slots.
    2. Run two classical Gram–Schmidt passes on the current column. In each pass compute all projection coefficients from the column at pass entry, then subtract those projections in order. Sum the two sets of coefficients into the output column.
    3. Compute the residual norm $t$. If $t\le\operatorname{fl}(\tau s)$, write a zero extension column. Otherwise write the residual divided by $t$ and set the diagonal coefficient to $t$. Continue with the next column.
  algorithm_sources:
  - decl:NLAlib.CGS2.cgs2ExtendRoutine
work:
  cost: For candidate $j$ (zero-based), each pass uses $k+j$ dots, negations and vector updates. The static count charges
    the larger normalization or deflation branch; linear-cost vector calls give $O(n\ell(k+\ell))$ work at positive sizes.
  operations:
  - name: Projection dots and updates
    count: $2(k+j)$ each
    guarantee: For input column $j$, both classical passes visit the old basis and preceding new columns.
  - name: Norms
    primitive: norm
    count: 2 per input column
    guarantee: Measure the original column and the twice-projected residual before the threshold test.
space:
  storage:
  - name: Abstract cells
    count: $k+\ell+3$ plus called workspace
    details: Coefficients and three scalar temporaries are scoped. The maximum invoked workspace includes a classical
      pass temporary; caller-owned blocks are separate.
evidence:
  cost_sources:
  - decl:NLAlib.CGS2.stmtCost_cgs2Extend
  - decl:NLAlib.CGS2.stmtPeak_cgs2Extend_le
models:
  exact:
    contract:
      model_note: The operation contracts are those of [exact Level 1 BLAS](/explore/operation-models/level-one-blas/#exact-blas)
        on real vectors. The extension theorem assumes a zero threshold and admits each vector length it uses.
    result:
      assumptions: Exact arithmetic, exact level-one primitives and comparisons, admissible operands and $\tau=0$. The
        old basis may include zeros.
      accuracy: The decoded arrays meet the [exact extension contract](#exact-execution) on every admitted input. Orthogonality
        conclusions carry the contract’s basis hypotheses.
      sources:
      - decl:NLAlib.CGS2.cgs2ExtendRoutine_meets_exact
  standard:
    contract:
      model_note: The vector calls can use [the sequential relative BLAS guarantee](/explore/operation-models/level-one-blas/#blas).
        The two-pass theorem additionally constrains the norm, scaling and orthogonality errors at the dimensions used.
    result:
      assumptions: Positive rational threshold, standard scalar rounding, exact comparisons and the [rounded extension
        hypotheses](#rounded-execution), including the pass budget $c$, norm and scaling budget $E$, and basis window
        $\eta_0$.
      accuracy: The routine meets the rounded extension contract with $\mu=4c+8(\eta_0+c)^2/\tau+5E$ and $\varepsilon=3c+2E+2\tau$.
        These bounds include threshold deflation.
      sources:
      - decl:NLAlib.CGS2.cgs2ExtendRoutine_meets
::: end-implementation

## @procedure

{{ statement:nlalib-cgs2-cgs2extendroutine-af080b3b }}

This returns an extension and its coefficient block. It does not run a complete dense QR factorization on an arbitrary input matrix.

{{ generated:implementation-source }}

## @contract

{{ generated:arithmetic-model-selector }}

The program uses scalar operations, level-one vector operations (dot product, vector update, norm, scaling, copy), and comparisons. The statements below are for two models: exact real scalar arithmetic with exact level-one operations, where the threshold is $0$; and the standard model of rounded arithmetic with level-one error contracts and exact comparisons, where the threshold is positive. Scalars are real.

## @resources

::: theorem decl:NLAlib.CGS2.stmtCost_cgs2Extend name="Block extension call count"
For column $c$, the two passes each use $k+c$ dots, negations and length-$n$ vector updates. The column also uses two norms, $\ell$ zero literals for the coefficient tail, $k+c$ coefficient additions, a threshold literal, a multiplication and a comparison. The count charges the larger deflation branch: $n$ zero literals, or a vector copy, vector division and scalar copy. The exact static count is the sum `cgs2ExtendCount` over all $\ell$ columns. These are primitive calls, with the branch count an upper bound on a particular run.
:::

::: theorem decl:NLAlib.CGS2.stmtPeak_cgs2Extend_le name="Extension workspace"
The tree holds $k+\ell$ coefficient scratch cells and three scalar cells. In addition it borrows the largest called operation's workspace, including the one-cell temporary of a classical pass, as specified by `cgs2ExtendPeak`. Caller storage for the old basis, new basis block, updated input block and coefficient block is separate. With linear-cost length-$n$ vector primitives and positive dimensions, numerical work is $O(n\ell(k+\ell))$.
:::

## @results

The exact contract (an exact extension of a basis by a block) is defined on the [Golub–Kahan process](/explore/algorithms/golub-kahan/) page, and the rounded contract with parameters $(\eta_0,\mu,\varepsilon)$ on its [implementation](/explore/algorithms/golub-kahan/implementations/full-reorthogonalization/) page. The first statement of each pair below is about decoded matrices; the second is about the program.

::: model exact
{{ statement:cgs2-basis-extension }}

{{ statement:nlalib-cgs2-cgs2extendroutine-meets-exact }}

::: end-model

::: model standard
{{ statement:cgs2-basis-extension-error }}

{{ statement:nlalib-cgs2-cgs2extendroutine-meets }}
::: end-model

These statements certify the extension program against its two contracts. The library also has generic linked-driver theorems parameterized by an extension meeting the corresponding contract; this page does not instantiate and present those theorems for CGS2.

::: theorem decl:NLAlib.Krylov.GolubKahan.Band.linkedSolveRoutine_meets_exact name="Generic exact driver composition"
The block Golub–Kahan driver linked with an extension routine meets its exact contract when that extension meets the required exact extension contract, together with the driver's matrix-vector and sampling assumptions.
:::

::: theorem decl:NLAlib.Krylov.GolubKahan.Band.Rounded.linkedSolveRoutine_meets name="Generic rounded driver composition"
The corresponding rounded theorem requires an extension meeting the stated rounded contract, matrix-vector error contracts, sampling and the driver's parameter and admission hypotheses. It does not remove the extension's threshold and small-error conditions.
:::

## @coverage

A general dense QR driver and its triangular-factor interface are separate from the extension guarantees shown here. An explicit CGS2 instantiation of the generic block Golub–Kahan composition is not presented. The rounded model's threshold and small-error hypotheses remain part of its contract; a positive threshold alone is not an orthogonality guarantee.

## @analysis Results on the extension contracts

{{ generated:results }}

## @background

{{ generated:mathematical-method }}

## @guide

{{ generated:source-guides }}
