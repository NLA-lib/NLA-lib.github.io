---
uid: 3e83c948-00cd-4c91-8ce4-5f1e125fa1e5
kind: analysis
id: ritz-values
algorithm: lanczos
title: Ritz value approximation
summary: Convergence of extreme eigenvalues, residual estimates and the effects of rounding.
status: ready
order: 3
theory: [spectral-theory, chebyshev-polynomials]
analysis_dependencies: [lanczos/exact, lanczos/perturbed]
result_ids: [ritz-value-gap-free]
---

The eigenvalues of the small tridiagonal matrix are the Ritz values in exact arithmetic. Two questions matter in practice. How quickly does the largest Ritz value approach the top of the spectrum? How accurately does a particular Ritz pair satisfy the original eigenvalue equation?

## Extreme eigenvalues in exact arithmetic

The starting vector determines how much of each eigenspace Lanczos sees. A bound using separation at the top of the spectrum can be sharper than one that must also cover a cluster.

{{ statement:entry-723a8abd-3e38-5f88-a034-a1b0562dc16f }}

{{ generated:results }}

## Gaussian starting vector

This estimate assumes a Gaussian law for the start. A solver receiving a fixed vector supplies no distributional guarantee on its own.

{{ statement:entry-bc187170-d6ab-5cc7-a0fc-a613a58a6650 }}

## Ritz pairs of a perturbed recurrence

Let $\mathbf{T}_k\mathbf{y}=\theta\mathbf{y}$ with $\|\mathbf{y}\|_2=1$. For the ordinary three-term run the residual depends on the last coordinate $y_k$, the coupling $\beta_k$ and the local errors. The vector $\mathbf{V}_k\mathbf{y}$ can have a different norm from $\mathbf{y}$, so the residual estimate concerns the unnormalized vector.

{{ statement:entry-45402c52-00f1-590a-94ec-492e6929c68f }}

{{ statement:entry-95f178f2-030a-5479-b195-5c4660af3b80 }}

{{ statement:entry-ad185187-bc15-5b75-b77e-4eeca6bed53f }}

## Related analyses

{{ generated:analysis-dependencies }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
