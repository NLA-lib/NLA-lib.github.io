---
uid: f417999f-5203-5b07-af13-e650afcc080f
kind: algorithm
id: spectral-bisection
title: Hermitian spectral bisection (Shah)
summary: Use a spectral split to separate invariant subspaces.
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

Spectral bisection divides a Hermitian eigenproblem into smaller problems on invariant subspaces. After solving those problems, it combines their bases to recover the eigenvectors of the original matrix.

For a general complex matrix, Colbrook's subdivision uses planar cuts and returns an upper triangular Schur factor. [Complex Schur spectral subdivision (Colbrook)](/explore/algorithms/spectral-subdivision/)

## Implementations

{{ generated:implementations }}

## Approach

A shift selects where to split the spectrum. Shah’s implementation approximates the sign of the shifted matrix and uses its positive and negative spectral subspaces for the two children. Its [precision theorem](/explore/algorithms/spectral-bisection/implementations/shah/#precision) relates the required arithmetic precision to the accuracy target and failure probability.

## Components

{{ generated:components }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}
