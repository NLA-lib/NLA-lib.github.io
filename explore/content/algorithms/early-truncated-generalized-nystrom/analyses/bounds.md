---
uid: 178a5f0d-0e9a-4c7b-9308-b55c112ca9d8
kind: analysis
id: bounds
algorithm: early-truncated-generalized-nystrom
title: Early truncation in generalized Nyström
summary: The Gaussian relative-error guarantee depends on both sketch dimensions and the target rank.
status: ready
order: 0
theory:
- pseudoinverses
- random-matrices
- best-rank-approximation
- sketching-theory
- randomized-low-rank-theory
result_ids:
- etgn
---

The Gaussian relative-error guarantee depends on both sketch dimensions and the target rank.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

{{ statement:etgn }}

## Further results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
