---
uid: f9aafc87-a5e1-47a9-981c-6bd23da1fc19
kind: algorithm
id: spectral-subdivision
title: Complex Schur spectral subdivision (Colbrook)
summary: Split the complex plane to compute a nearly unitary basis and an upper triangular Schur factor for a general complex matrix.
status: ready
order: 27
library_algorithm: spectral-subdivision
library_results: false
theory:
- spectral-theory
- perturbation-theory
- random-sampling-models
search_aliases:
- Colbrook Schur decomposition
- logarithmic-precision Schur
- non-Hermitian spectral divide and conquer
- inverse Newton matrix sign
---

Given a complex square matrix $A$, seek $A\approx QTQ^*$ with $Q$ nearly unitary and $T$ upper triangular. A Schur form exists even for a matrix with defective eigenvalues. Its diagonal gives the eigenvalues of the triangular factor, and the entries above the diagonal retain couplings between invariant subspaces.

Colbrook cuts the complex plane alternately along vertical and horizontal lines. A matrix-sign iteration isolates one side of each cut. A sampled basis then turns that spectral split into a block upper triangular form. Shah's related method uses real-line cuts for Hermitian diagonalization. [Hermitian spectral bisection (Shah)](/explore/algorithms/spectral-bisection/)

## Implementations

{{ generated:implementations }}

## Mathematical background

{{ statement:spectral-subdivision-grid-separation }}

{{ statement:spectral-subdivision-instruction-count }}

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}
