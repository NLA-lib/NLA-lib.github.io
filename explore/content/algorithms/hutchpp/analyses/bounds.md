---
uid: d7e0f268-a1ba-4ffc-a9d1-1d0416b979ae
kind: analysis
id: bounds
algorithm: hutchpp
title: Hutch++ trace error
summary: A low-rank contribution is separated from a sampled residual.
status: ready
order: 0
theory:
- random-matrices
- concentration
library_algorithm: hutchpp
result_ids:
- hutchpp-unbiased
---

A low-rank contribution is separated from a sampled residual. The moment and tail bounds specify how the probe budget controls the error.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

{{ statement:hutchpp-unbiased }}

## Further results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
