---
uid: f417999f-5203-5b07-af13-e650afcc080f
kind: algorithm
id: hermitian-spectral-bisection
title: Hermitian spectral bisection
summary: Split the real spectrum, diagonalize the smaller Hermitian matrices, and lift their eigenvectors into the original space.
status: ready
order: 26
theory:
- spectral-theory
- perturbation-theory
- random-sampling-models
implementation_groups:
- title: Shah’s EIGH
  implementations: [shah-eigh, shah-eigh-automatic-scaling]
library_algorithm: spectral-bisection
library_results: false
search_aliases:
- Hermitian spectral bisection (Shah)
- Hermitian diagonalization
- EIGH
- Shah diagonalization
- spectral divide and conquer
- Hermitian eigensolver in linear precision
- eigh
---

Hermitian spectral bisection computes eigenvalues and eigenvectors by splitting the spectrum of a Hermitian matrix $\mathbf A$ into smaller eigenproblems. Choose a real cut $s$ between eigenvalues. The eigenvectors with eigenvalues below and above $s$ span two orthogonal invariant subspaces. The dimensions of the two subspaces can be quite different.

Let the columns of $\mathbf V_-$ and $\mathbf V_+$ be orthonormal bases for the two subspaces. The smaller matrices are $\mathbf V_-^*\mathbf A\mathbf V_-$ and $\mathbf V_+^*\mathbf A\mathbf V_+$. Diagonalize each recursively. An eigenvector $\mathbf y$ of the first compression lifts to $\mathbf V_-\mathbf y$ in the original coordinates, and likewise on the other side. Combining both sets of lifted vectors gives the full eigenbasis. A numerical routine must choose the cuts, approximate the subspaces, and decide when each block is sufficiently resolved.

## Implementations

Shah’s EIGH uses a random shift and a Newton–Schulz iteration to approximate each split. The supplied-radius program takes a norm bound from the caller. The automatic program estimates a scale and computes its iteration budgets from the requests.

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Related algorithms

For a general complex matrix, a spectral split gives a block upper triangular form. Recursion on the diagonal blocks yields a Schur factorization. [Complex Schur decomposition by spectral subdivision](/explore/algorithms/complex-schur-spectral-subdivision/)

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}
