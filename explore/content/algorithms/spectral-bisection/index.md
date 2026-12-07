---
uid: f417999f-5203-5b07-af13-e650afcc080f
kind: algorithm
id: spectral-bisection
title: Hermitian spectral bisection (Shah)
summary: Approximate the eigendecomposition of a Hermitian matrix by randomized spectral bisection.
status: ready
order: 26
theory:
- spectral-theory
- perturbation-theory
- random-sampling-models
library_algorithm: spectral-bisection
library_results: false
search_aliases:
- Hermitian diagonalization
- EIGH
- Shah diagonalization
- spectral divide and conquer
- Hermitian eigensolver in linear precision
- eigh
uses:
- newton-schulz-sign
- deflation
---

Shah’s algorithm diagonalizes a Hermitian matrix by splitting its spectrum at a random shift. It approximates the matrix sign, projects Gaussian matrices onto the two estimated invariant subspaces and obtains bases by QR. After diagonalizing the two compressed matrices, it lifts their bases back to the original space.

The implementation theorem bounds the spectral-norm residual and the loss of orthogonality together, with a prescribed failure probability. [Shah’s randomized Hermitian eigensolver](/explore/algorithms/spectral-bisection/implementations/shah/#counted-diagonalization)

## Implementations

{{ generated:implementations }}

## Related algorithms

Colbrook’s planar spectral subdivision computes a Schur factorization for a general complex matrix. [Complex Schur spectral subdivision](/explore/algorithms/spectral-subdivision/)

## Components

{{ generated:components }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}
