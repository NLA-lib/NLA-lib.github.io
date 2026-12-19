---
uid: fe9656c4-1fef-4ca6-9fca-f8c2346be102
kind: analysis
id: exact
algorithm: fom
title: The exact FOM projection
summary: Arnoldi reduces the problem to a small projected system.
status: ready
requires_certificate: NLAlib.Krylov.OracleSolvers.fom_eq
order: 0
theory:
- krylov-spaces
- subspaces
analysis_dependencies:
- arnoldi/exact
---

Arnoldi reduces the problem to a small projected system. The pseudoinverse specifies the coefficients even for a singular compression.

Let $k$ count completed steps from a zero initial guess. All statements below use exact arithmetic.

::: theorem decl:NLAlib.Krylov.OracleSolvers.fom_eq name="Projected solution"
For real square $\mathbf A$, let $\mathbf V$ be the $k$-column modified Gram–Schmidt Arnoldi matrix from $\mathbf b$. The library’s zero-start Galerkin iterate satisfies $$\mathbf x_k=\mathbf V(\mathbf V^{\mathsf{T}}\mathbf A\mathbf V)^\dagger\mathbf V^{\mathsf{T}}\mathbf b.$$
:::

The [zero-start implementation](/explore/algorithms/fom/implementations/basis/) returns the Galerkin iterate for positive definite $\mathbf{A}$, so it agrees with CG. After Arnoldi breakdown, zero columns pad the basis to the requested size.

For a singular projected system, the routine chooses the minimum-norm least-squares coefficients using the pseudoinverse. If the projected equations are inconsistent, the returned residual need not satisfy the condition of orthogonality to the Krylov space.

## Related analyses

{{ generated:analysis-dependencies }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
