---
uid: 161383cb-198b-44ff-8946-c0f5cc11d137
kind: analysis
id: perturbed
algorithm: lanczos-quadrature
title: Quadrature from perturbed Lanczos runs
summary: Error for the computed starting direction and transfer to a reorthogonalized prefix.
status: ready
order: 1
theory: [finite-precision-krylov, orthogonal-polynomials]
analysis_dependencies: [lanczos/perturbed, lanczos/reorthogonalization, lanczos-quadrature/exact]
---

The ordinary and reorthogonalized recurrences give different ways to justify quadrature with computed coefficients. The small tridiagonal function is evaluated exactly in both comparisons.

## Ordinary three-term recurrence

The target here is a quadratic form in the normalized computed first direction. The bound combines polynomial approximation on an enlarged interval with the effect of the backward perturbation. The subscript $00$ denotes the first diagonal entry.

{{ statement:entry-6f1e12f5-1e2c-5e1c-b2fb-4b994584196d }}

## Reorthogonalized prefix

For the admissible prefix described in the full reorthogonalization analysis, the computed tridiagonal is exact for a nearby matrix and the original starting vector. This controls the change of quadratic form. Quadrature on the nearby matrix still has its own approximation error.

{{ statement:entry-11c4284e-b2ea-516d-aa9a-47f07f62d9a6 }}


## Related analyses

{{ generated:analysis-dependencies }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
