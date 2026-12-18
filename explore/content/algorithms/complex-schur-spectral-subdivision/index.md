---
uid: f9aafc87-a5e1-47a9-981c-6bd23da1fc19
kind: algorithm
id: complex-schur-spectral-subdivision
title: Complex Schur decomposition by spectral subdivision
summary: Reduce a complex matrix to Schur form by separating an invariant subspace and recursively triangularizing the two diagonal blocks.
status: ready
order: 27
library_algorithm: spectral-subdivision
library_results: false
theory:
- spectral-theory
- perturbation-theory
search_aliases:
- Complex Schur spectral subdivision (Colbrook)
- Colbrook Schur decomposition
- logarithmic-precision Schur
- non-Hermitian spectral divide and conquer
- inverse Newton matrix sign
---

Every complex square matrix has a Schur factorization $\mathbf A=\mathbf Q\mathbf T\mathbf Q^*$ with $\mathbf Q$ unitary and $\mathbf T$ upper triangular, even when the matrix has no eigenbasis. Spectral subdivision constructs this factorization recursively by separating groups of eigenvalues in the complex plane.

Choose a spectral region and find an orthonormal basis $\mathbf U_1$ for its invariant subspace. Complete it to a unitary matrix $\mathbf U=[\mathbf U_1\;\mathbf U_2]$. Invariance gives $\mathbf U_2^*\mathbf A\mathbf U_1=0$, so the transformed matrix is block upper triangular. Its upper-right block $\mathbf C=\mathbf U_1^*\mathbf A\mathbf U_2$ can be nonzero.

Compute Schur factorizations of the two diagonal blocks recursively, with unitary factors $\mathbf Q_1$ and $\mathbf Q_2$. The full Schur basis is $[\mathbf U_1\mathbf Q_1\;\mathbf U_2\mathbf Q_2]$, and the upper-right block becomes $\mathbf Q_1^*\mathbf C\mathbf Q_2$. The diagonal of the resulting triangular matrix gives the eigenvalues.

## Implementations

Colbrook’s Schur routine alternates vertical and horizontal cuts and approximates the subspace for each cut with a matrix-sign iteration. Its implementation page gives the cut schedule, stopping rules, and finite-precision theorem.

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Related algorithms

For a Hermitian matrix, a real cut separates two orthogonal invariant subspaces, and the final factor is diagonal. [Hermitian spectral bisection](/explore/algorithms/hermitian-spectral-bisection/)

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}
