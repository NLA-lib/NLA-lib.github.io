---
uid: f9f21f8a-b706-5973-b2c8-d108240c997b
kind: algorithm
id: lanczos
title: Lanczos process
summary: Build a Krylov basis and a tridiagonal compression of a symmetric operator.
status: ready
order: 1
theory:
- krylov-spaces
- spectral-theory
- orthogonal-polynomials
- finite-precision-krylov
library_algorithm: lanczos
search_aliases:
- Lanczos recurrence
- Lanczos tridiagonalization
- finite precision Lanczos
- matrix-free Lanczos
source_guides:
- docs/algorithms/Lanczos.md
library_results: false
---

For a symmetric matrix $\mathbf{A}$ and starting vector $\mathbf{b}$, Lanczos builds a Krylov basis and a small tridiagonal matrix using one matrix–vector product per active step.

{{ generated:source-guides }}

## Implementations

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Applications

{{ generated:applications }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}
