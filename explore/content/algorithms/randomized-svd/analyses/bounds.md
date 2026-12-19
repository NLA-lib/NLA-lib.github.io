---
uid: 7657eb9b-d173-4cf7-8f5e-8b75520f4715
kind: analysis
id: bounds
algorithm: randomized-svd
title: Randomized range-finder error
summary: The range projection gives a deterministic error decomposition.
status: ready
order: 0
theory:
- singular-values
- random-matrices
- best-rank-approximation
- randomized-low-rank-theory
library_algorithm: randomized-svd
library_results: false
result_ids:
- range-finder-structural-bound
- randomized-svd-expected-error
- randomized-svd-tail
- randomized-svd-lower-bound
---

The range projection gives a deterministic error decomposition. A Gaussian start yields expectation and tail estimates under the stated dimension conditions.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

{{ statement:randomized-svd-expected-error }}

The range approximation is the common starting point for late truncation. Early truncation instead selects a smaller subspace from the sketch before projecting the matrix.

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
