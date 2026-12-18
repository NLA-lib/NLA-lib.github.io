---
uid: 7e37ee40-172f-42b7-815b-a20c9bcdf9b0
kind: analysis
id: exact
algorithm: lanczos-matrix-function
title: Exact Lanczos matrix functions
summary: Polynomial exactness, interpolation and near-optimality of the lifted approximation.
status: ready
order: 0
theory: [matrix-polynomials, polynomial-approximation]
analysis_dependencies: [lanczos/exact, conjugate-gradient/lanczos]
---

The small matrix captures the action of low-degree polynomials on the starting vector. This gives a way to bound the error even when the target function is not a polynomial.

## Compression and lifting

{{ statement:nlalib-lanczosfa-bc762b7b }}

{{ statement:entry-793618af-b438-5251-9e1a-acb242dd734f }}

{{ statement:entry-84348898-f0eb-5b7b-89eb-b0abb1dc5fb6 }}

## Interpolation and exactness

Interpolating the function at the eigenvalues of the compression turns the approximation into a polynomial action on the original operator. At the Krylov grade the subspace is invariant.

{{ statement:entry-d92f32a4-6db9-57f9-afff-ae4712dda905 }}

{{ statement:entry-5d7d4e70-75df-5dbd-b253-5fc2ebd69d89 }}

## Approximation error

An interval estimate uses the best uniform polynomial approximation. Near-optimality compares the result with the best vector attainable in a Krylov space.

{{ statement:lanczos-fa-uniform-bound }}

{{ statement:entry-9f290078-5e91-5a7a-b19e-cc8d43b8b7de }}

{{ statement:entry-76e9e78e-a1de-5455-a7c5-1a368fd364b0 }}

{{ statement:entry-c94b8241-564e-5b8a-a15b-23311631158e }}

## The inverse function

{{ statement:entry-8ede3e75-01f1-52ee-ac5e-09bd60a613a0 }}


## Related analyses

{{ generated:analysis-dependencies }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
