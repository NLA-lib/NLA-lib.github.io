---
uid: 9089eff6-5ea6-442e-866b-1ddda881536b
kind: analysis
id: exact
algorithm: gmres
title: GMRES optimality and convergence
summary: Residual minimization gives a polynomial comparison principle.
status: ready
order: 0
theory:
- krylov-spaces
- subspaces
analysis_dependencies:
- arnoldi/exact
library_results: false
result_ids:
- gmres-optimality
- gmres-petrov-galerkin
- gmres-polynomial-bound
- gmres-diagonalizable-bound
- gmres-field-of-values-bound
- gmres-finite-termination
- gmres-arnoldi
- gmres-givens
- gmres-residual-estimate
- gmres-bound-from-pseudospectral-circle
- gmres-bound-from-spectrum-margin
---

Residual minimization gives a polynomial comparison principle. Spectral, field-of-values and pseudospectral bounds use different information about the operator.

{{ statement:gmres-optimality }}

## Further results

{{ generated:results }}

## Related analyses

{{ generated:analysis-dependencies }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
