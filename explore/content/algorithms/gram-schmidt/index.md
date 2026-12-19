---
uid: 51ba6550-8249-54f2-b2dc-966d6b4116af
kind: algorithm
id: gram-schmidt
title: Gram–Schmidt orthogonalization
summary: Construct an orthonormal basis from input vectors.
status: ready
order: 22
theory:
- subspaces
- matrix-factorization-theory
library_algorithm: gram-schmidt
search_aliases:
- Gram-Schmidt
- classical Gram–Schmidt
- CGS
- CGS2
- modified Gram–Schmidt
- MGS
- QR factorization
source_guides:
- docs/algorithms/Gram-Schmidt.md
library_results: false
---

Gram–Schmidt constructs orthogonal columns by subtracting projections onto earlier basis columns. The mathematical construction permits dependent input columns: the corresponding output column is zero, while the nonzero output columns form an orthonormal basis of the input range.

The implementations below have distinct interfaces. **Modified Gram–Schmidt (MGS)** overwrites the input with basis columns and has exact vector and fully scalar certificates; it does not store R. **Classical Gram–Schmidt (CGS)** stores Q and the upper triangle of R and has rounded execution and componentwise backward-error results. **Two-pass CGS (CGS2)** extends an existing basis by a block, with a threshold test that drops columns; its exact and rounded extension guarantees do not by themselves supply a complete dense QR driver.

For reflector and rotation approaches, see [QR factorization](/explore/algorithms/qr/).

{{ generated:source-guides }}

## Implementations

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Definition

{{ statement:nlalib-gramschmidtq-47fa9a99 }}

## Used by other algorithms

{{ generated:applications }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}
