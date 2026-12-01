---
uid: b1de29e7-6914-5ba0-8297-0b309905a35a
kind: implementation
id: modified
algorithm: gram-schmidt
title: Modified Gram–Schmidt (MGS)
summary: Orthogonalize the stored columns in place, updating each residual after every projection.
status: ready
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
  arithmetic: exact
- id: scalar
  arithmetic: exact
  program: stored-scalar
source_guides:
- docs/algorithms/Gram-Schmidt.md
---

The checked program overwrites an $n\times m$ input matrix with the mathematical Gram–Schmidt columns. Dependent columns are allowed: a zero residual stays zero. This endpoint returns the basis matrix, rather than storing a triangular coefficient matrix.

{{ generated:source-guides }}

## Algorithm

{{ statement:nlalib-mgs-factorprogram-8f827d72 }}

{{ generated:implementation-source }}

## Model of arithmetic

{{ generated:arithmetic-model-selector }}

::: model exact
This model presents exact real or complex field arithmetic with Hermitian dot products, vector updates, division by a scalar, square roots, and real-part comparisons. The primitive contracts permit the in-place column views used by the program. The normalization guard handles dependent columns and zero dimensions.

::: end-model

::: model scalar
The fixed scalar lowering replaces every vector primitive by scalar field instructions and explicit conjugation. Its exact real or complex word model has no BLAS operation names or vector-operation assumptions. It computes the same basis-only output.
::: end-model

A cell is one abstract field value. Translating a complex value to physical real/imaginary storage is a separate representation choice.

## Operations and Storage

::: model exact
The column sweeps make $m(m-1)/2$ projection dot products, the same number of vector updates and scalar negations, and $m$ additional self-dot products. There are $m$ zero literals and equality tests, and at most $m$ square roots and vector normalizations. For $n,m\ge1$, with linear-cost length-$n$ vector primitives, numerical work is $O(nm^2)$. The canonical certificate also covers zero dimensions and counts structural instructions.

{{ statement:nlalib-mgs-factor-peak-le }}
::: end-model

::: model scalar
::: theorem decl:NLAlib.MGS.Scalar.Certification.staticPeak_program name="Scalar workspace"
The fully linked scalar program needs at most three additional stored scalar cells, independently of dimensions and rank. The supplied matrix occupies $nm$ cells. Its size-only instruction manifest counts scalar arithmetic, conjugation, comparisons and structural instructions; this is not a BLAS-call count.
:::
::: end-model

## Accuracy

::: model exact
{{ statement:nlalib-mgs-factorroutine-meets }}
::: end-model

::: model scalar
::: definition decl:NLAlib.MGS.Scalar.Certification.algorithm name="Exact scalar certificate"
The algorithm certificate connects this fixed scalar program to the same mathematical Gram–Schmidt basis for every raw matrix, including dependent columns and zero dimensions. The specification accounts for work and span from the actual instruction manifest, three scratch cells and total supplied-matrix-plus-scratch storage $nm+3$.
:::
::: end-model

## Not yet presented

Neither offered model is a rounded-arithmetic MGS guarantee. This endpoint does not store R; full QR coefficients and a rounded orthogonality analysis require separate evidence.

## Mathematical method

{{ generated:mathematical-method }}
