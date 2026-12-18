---
uid: 03fecd0e-1531-4611-aa40-41d79c5587df
kind: analysis
id: bounds
algorithm: nystrom
title: Nyström structure and random error
summary: A structural bound links the sampled subspace to approximation error.
status: ready
order: 0
theory:
- pseudoinverses
- random-matrices
- randomized-low-rank-theory
library_algorithm: nystrom
library_results: false
result_ids:
- nystrom-structural-bound
- nystrom-helps
- randomized-nystrom-expected-error
- randomized-nystrom-tail
- randomized-nystrom-lower-bound
- nystrom-two-eigenvalue-instance
---

A structural bound links the sampled subspace to approximation error. Random sketches and explicit examples give complementary estimates.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

{{ statement:randomized-nystrom-expected-error }}

## Further results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
