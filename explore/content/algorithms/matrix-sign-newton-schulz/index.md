---
uid: 2e7c2cd3-bfbc-54a0-9422-71300543dd77
kind: algorithm
id: matrix-sign-newton-schulz
title: Newton–Schulz iteration for the matrix sign
summary: Use a polynomial iteration to approximate a matrix sign function.
status: ready
order: 27
theory:
- matrix-polynomials
- polynomial-approximation
library_algorithm: newton-schulz-sign
search_aliases:
- Newton–Schulz sign iteration
- matrix sign function
- SIGN
- inverse-free sign iteration
- Newton–Schulz
source_guides:
- docs/algorithms/Sign-Deflation.md
library_results: false
---

The Newton–Schulz iteration uses a polynomial recurrence to approximate the sign of a Hermitian matrix. A spectral gap away from zero and a suitable initial scale control convergence. The stored implementation below includes Hermitian completion, an entrywise stopping test and a finite iteration cap; its returned iterate has a numerical guarantee only under the explicit precision and cap hypotheses.

{{ generated:source-guides }}

## Implementations

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Definition

{{ statement:newton-schulz-sign-iteration-33cd8a3d }}

## Used by other algorithms

{{ generated:applications }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}
