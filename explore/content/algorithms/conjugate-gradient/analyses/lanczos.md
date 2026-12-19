---
uid: 2b1226ff-980a-4c72-a78a-6c7439022b3e
kind: analysis
id: lanczos
algorithm: conjugate-gradient
title: CG–Lanczos correspondence
summary: Recover CG iterates from a tridiagonal problem and estimate energy error by quadrature.
status: ready
order: 2
theory: [krylov-spaces, spectral-theory]
analysis_dependencies: [conjugate-gradient/exact, lanczos/exact]
---

Starting Lanczos from the initial residual gives coordinates for the CG correction. The same tridiagonal matrix also describes a quadrature rule for the energy error.

## Projected solve

For $\mathbf r_0=\mathbf b-\mathbf A\mathbf x_0$, let $\mathbf Q$ collect the Lanczos vectors and let $\mathbf T$ be the tridiagonal projection. The first coordinate of the projected right-hand side is $\|\mathbf r_0\|_2$. The pseudoinverse in the formula covers the library's convention after termination.

{{ statement:entry-38342b39-b8eb-5460-afbc-59fe3832654f }}

## Quadrature and the energy error

For a positive definite system, the initial squared energy error is $\mathbf r_0^{\mathsf H}\mathbf A^{-1}\mathbf r_0$. Gauss quadrature approximates this quantity using the projected problem. The difference gives the squared energy error still present in the CG iterate.

{{ statement:entry-c734cb04-fd47-5ab8-913b-0f2ad9488d91 }}

{{ statement:entry-e34ae886-e86b-5a12-8d4b-4027073d4d2f }}

## Related analysis

{{ generated:analysis-dependencies }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
