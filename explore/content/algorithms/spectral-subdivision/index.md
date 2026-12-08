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

Every complex square matrix has a Schur form, including matrices with defective eigenvalues. The diagonal of the triangular factor gives the eigenvalues. Entries above the diagonal retain couplings between invariant subspaces.

Colbrook cuts the complex plane alternately along vertical and horizontal lines. A matrix-sign iteration isolates one side of each cut. A sampled basis then turns that spectral split into a block upper triangular form. Shah's related method uses real-line cuts for Hermitian diagonalization. [Hermitian spectral bisection (Shah)](/explore/algorithms/spectral-bisection/)

## Accuracy and scale

A supplied radius $R\ge\|\mathbf A\|_2$, $R>0$, sets the units of the residual. For rational $0<\delta,p<1/2$, the conservative dense driver returns an upper triangular factor and a basis with residual at most $\delta R$ and Gram defect at most $\delta$, jointly with probability at least $1-p$ under its kernel and precision assumptions. Its automatic-scaling variant uses a rounded Frobenius norm to target $\delta\|\mathbf A\|_2$. The implementation page gives the theorem for the selected library snapshot, the arithmetic assumptions and the costs of the underlying subdivision. [Colbrook implementation](/explore/algorithms/spectral-subdivision/implementations/colbrook/)

## Implementations

{{ generated:implementations }}

## Mathematical background

{{ statement:spectral-subdivision-grid-separation }}

{{ statement:spectral-subdivision-instruction-count }}

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}
