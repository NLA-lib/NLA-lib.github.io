---
uid: 177f3d23-3bbb-49f0-be7d-300ae8b499db
kind: analysis
id: exact
algorithm: lanczos-quadrature
title: Exact Lanczos quadrature
summary: The Gauss rule of the spectral measure and the sign of its error.
status: ready
order: 0
theory: [orthogonal-polynomials, spectral-theory]
analysis_dependencies: [lanczos/exact, lanczos-matrix-function/exact]
---

Taking the inner product of the lifted matrix-function approximation with the input vector leaves only one entry of the small matrix function.

## Gauss rule

{{ statement:nlalib-lanczosquadrature-6d8b12f4 }}

{{ statement:entry-3a153dcc-6cc8-5135-a29b-1827909311f3 }}

## Error and sign

The derivative of order $2q$ controls the sign of the error. At or beyond the Krylov grade the exact approximation already recovers the quadratic form.

{{ statement:lanczos-quadrature-remainder }}


## Related analyses

{{ generated:analysis-dependencies }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
