---
uid: cee2d3e6-fb6a-5d40-93ea-d6555a192c6f
kind: algorithm
id: iterative-refinement
title: Iterative refinement
summary: Improve a computed solution by solving for its residual, with each operation in its own precision.
status: ready
order: 28
theory:
- finite-precision
- perturbation-theory
- matrix-factorization-theory
library_algorithm: iterative-refinement
library_results: false
search_aliases:
- iterative refinement in three precisions
- three-precision iterative refinement
- mixed-precision iterative refinement
- multi-precision iterative refinement
- IR3
---

Iterative refinement improves an approximate solution of $\mathbf{A}\mathbf{x}=\mathbf{b}$ by repeatedly computing its residual, solving for a correction, and adding it. Its three operations need different accuracy, so they can run in different precisions: a cheap low-precision factorization can drive the iteration while the residual is computed more accurately. Carson and Higham's analysis of refinement in three precisions is the standard reference.

## Implementations

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Definition

{{ statement:iterative-refinement-acb8b8c2 }}

In refinement in three precisions the residual is computed at unit roundoff $u_r$ and stored at the working unit roundoff $u$, the correction is solved with factors computed at unit roundoff $u_f$, and the update is at $u$.

## Appears under these tasks

{{ generated:task-membership }}

## Mathematical background

{{ generated:theory }}
