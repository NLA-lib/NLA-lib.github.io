---
uid: b1de29e7-6914-5ba0-8297-0b309905a35a
kind: implementation
id: modified
algorithm: gram-schmidt
title: Modified Gram–Schmidt (MGS)
summary: Orthogonalize the stored columns in place, updating each residual after every projection.
status: ready
sections_collapsed: true
order: 1
implementation_declarations:
- NLAlib.MGS.factorRoutine
- NLAlib.MGS.factor
- NLAlib.MGS.factorColumn
- NLAlib.MGS.reduce
- NLAlib.MGS.normalize
- NLAlib.MGS.normalizeGuard
- NLAlib.MGS.Scalar.Certification.program
arithmetic_models:
- id: exact
  analyses: [gram-schmidt/bounds]
  guarantees: >-
    Scalar and level-one vector operations return their exact values, including the Hermitian inner product. Comparisons use the exact decoded values.
  arithmetic: exact
- id: scalar
  analyses: [gram-schmidt/bounds]
  custom_model: true
  guarantees: >-
    Real and complex scalar operations, including conjugation, return the exact decoded values. Tests on those values are exact.
  arithmetic: exact
  program: stored-scalar
source_guides:
- docs/algorithms/Gram-Schmidt.md
---

The checked program overwrites an $n\times m$ input matrix with the mathematical Gram–Schmidt columns. Dependent columns are allowed: a zero residual stays zero. This endpoint returns the basis matrix, rather than storing a triangular coefficient matrix.

::: implementation
schema: implementation/v1
id: in-place-basis
label: Main theorem
title: In-place modified Gram–Schmidt basis
procedure:
  input:
  - name: $\mathbf{A}$
    type: Writable $n\times m$ real or complex matrix
  output:
  - name: $\mathbf{Q}$
    type: Gram–Schmidt columns in the overwritten matrix buffer
    details: A dependent residual gives a zero column.
  algorithm: |-
    1. For $j=1,\ldots,m$, let $\mathbf{v}$ denote the current contents of column $j$.
       1. For $i=1,\ldots,j-1$, compute $a\gets \mathbf{q}_i^{\mathsf{H}}\mathbf{v}$ and overwrite $\mathbf{v}\gets \mathbf{v}-a\mathbf{q}_i$ before computing the next dot product.
       2. Compute $s\gets \mathbf{v}^{\mathsf{H}}\mathbf{v}$. If its real part is positive, divide the column by $\sqrt{s}$. Otherwise leave the zero residual in place.
    2. Return the overwritten matrix.
  algorithm_sources:
  - decl:NLAlib.MGS.factorRoutine
models:
  exact:
    contract:
      model_note: For real matrices the routine theorem specializes to [exact Level 1 BLAS](/explore/operation-models/level-one-blas/#exact-blas).
        The complex version requires Hermitian dot products.
    work:
      cost: There are $m(m-1)/2$ projection dots and updates, $m$ self-dots and at most $m$ normalizations. Work is $O(nm^2)$
        at positive sizes if vector primitives cost linear work.
      operations:
      - name: Projection dots, negations and updates
        count: $m(m-1)/2$ each
        guarantee: Each column is projected against its predecessors.
      - name: Norm tests
        count: $m$ self-dots
        guarantee: A nonzero residual also needs a square root and a vector division.
    space:
      storage:
      - name: Abstract field cells
        count: $nm+2+w$ resident
        details: Two scalar cells of scoped storage plus the primitive workspace envelope $w$.
    evidence:
      cost_sources:
      - decl:NLAlib.MGS.factor_peak_le
    result:
      assumptions: Use exact scalar and vector operations, Hermitian dots and exact comparisons on valid in-place column
        views.
      accuracy: The routine terminates and returns the exact basis columns, including at zero dimensions. It has no triangular-coefficient
        output.
      sources:
      - decl:NLAlib.MGS.factorRoutine_meets
  scalar:
    contract:
      model_note: The scalar implementation includes an explicit conjugation instruction. Its real specialization still
        has that instruction in the linked tree; the real scalar arithmetic profile has no conjugation opcode.
    procedure:
      algorithm_sources:
      - decl:NLAlib.MGS.Scalar.Certification.program
    work:
      cost: Work and sequential span follow the scalar instruction manifest, including loop and address charges.
      operations:
      - name: Projection loops
        count: $m(m-1)/2$ projections
        guarantee: Dots and updates expand to length-$n$ scalar loops with explicit conjugation.
      - name: Normalization loops
        count: At most $m$
        guarantee: The zero-residual test guards each scalar division loop.
    space:
      storage:
      - name: Abstract field cells
        count: $nm+3$ resident
        details: The lowered program needs at most three scratch cells beyond its supplied matrix.
    evidence:
      cost_sources:
      - decl:NLAlib.MGS.Scalar.Certification.staticPeak_program
    result:
      assumptions: Use the exact real or complex scalar model, including explicit conjugation and tests.
      accuracy: The fixed scalar loops produce the same exact basis for arbitrary inputs, including dependent columns.
      sources:
      - decl:NLAlib.MGS.Scalar.Certification.algorithm
::: end-implementation

## @procedure

{{ statement:nlalib-mgs-factorprogram-8f827d72 }}

{{ generated:implementation-source }}

## @contract

{{ generated:arithmetic-model-selector }}

::: model exact
This model presents exact real or complex field arithmetic with Hermitian dot products, vector updates, division by a scalar, square roots, and real-part comparisons. The primitive contracts permit the in-place column views used by the program. The normalization guard handles dependent columns and zero dimensions.

::: end-model

::: model scalar
The fixed scalar lowering replaces every vector primitive by scalar field instructions and explicit conjugation. Its exact real or complex word model has no BLAS operation names or vector-operation assumptions. It computes the same basis-only output.
::: end-model

A cell is one abstract field value. Translating a complex value to physical real/imaginary storage is a separate representation choice.

## @resources

::: model exact
The column sweeps make $m(m-1)/2$ projection dot products, the same number of vector updates and scalar negations, and $m$ additional self-dot products. There are $m$ zero literals and equality tests, and at most $m$ square roots and vector normalizations. For $n,m\ge1$, with linear-cost length-$n$ vector primitives, numerical work is $O(nm^2)$. The canonical certificate also covers zero dimensions and counts structural instructions.

{{ statement:nlalib-mgs-factor-peak-le }}
::: end-model

::: model scalar
::: theorem decl:NLAlib.MGS.Scalar.Certification.staticPeak_program name="Scalar workspace"
The fully linked scalar program needs at most three additional stored scalar cells, independently of dimensions and rank. The supplied matrix occupies $nm$ cells. Its size-only instruction manifest counts scalar arithmetic, conjugation, comparisons and structural instructions; this is not a BLAS-call count.
:::
::: end-model

## @results

::: model exact
{{ statement:nlalib-mgs-factorroutine-meets }}
::: end-model

::: model scalar
::: definition decl:NLAlib.MGS.Scalar.Certification.algorithm name="Exact scalar certificate"
The algorithm certificate connects this fixed scalar program to the same mathematical Gram–Schmidt basis for every raw matrix, including dependent columns and zero dimensions. The specification accounts for work and span from the actual instruction manifest, three scratch cells and total supplied-matrix-plus-scratch storage $nm+3$.
:::
::: end-model

## @coverage

Neither offered model is a rounded-arithmetic MGS guarantee. This endpoint does not store R; full QR coefficients and a rounded orthogonality analysis require separate evidence.

## @background

{{ generated:mathematical-method }}

## @guide

{{ generated:source-guides }}
