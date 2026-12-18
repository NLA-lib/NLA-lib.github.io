---
uid: 2e0370c5-dfb6-5566-a7d4-1cd0e423a125
kind: algorithm
id: lanczos-matrix-function
title: Lanczos matrix-function approximation
summary: Approximate $f(\mathbf{A})\mathbf{b}$ by evaluating $f$ on the small tridiagonal matrix and lifting the result
  through the Lanczos basis.
status: ready
order: 2
theory:
- matrix-polynomials
- polynomial-approximation
- finite-precision-krylov
uses:
- lanczos
library_results: false
---

Approximate $f(\mathbf{A})\mathbf{b}$ by evaluating $f$ on the small tridiagonal matrix and lifting the result through the Lanczos basis.

## Implementations

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Components

{{ generated:components }}

## Applications

{{ generated:applications }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}
