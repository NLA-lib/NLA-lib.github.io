---
uid: 862c8ba9-521b-5555-955e-1d6459e64017
kind: algorithm
id: conjugate-gradient
title: Conjugate gradient (CG)
summary: Solve a symmetric positive-definite system $\mathbf{A}\mathbf{x}=\mathbf{b}$ using a short Krylov recurrence.
status: ready
order: 0
theory:
- krylov-spaces
- polynomial-approximation
- spectral-theory
- chebyshev-polynomials
- finite-precision-krylov
library_algorithm: cg
families:
- galerkin-methods
search_aliases:
- Hestenes–Stiefel
- HSCG
- conjugate gradients
- matrix-free CG
- finite precision CG
source_guides:
- docs/algorithms/Conjugate-Gradient.md
library_results: false
---

Solve a symmetric positive-definite system $\mathbf{A}\mathbf{x}=\mathbf{b}$ using a short Krylov recurrence.

{{ generated:source-guides }}

## Implementations

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Used by other algorithms

{{ generated:applications }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}

## Family

{{ generated:families }}
