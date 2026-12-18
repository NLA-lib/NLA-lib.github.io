---
uid: 5a89871e-2dbf-47e0-afb3-41d57b1abb7c
kind: analysis
id: bounds
algorithm: girard-hutchinson
title: Trace estimator moments and tails
summary: The probe law determines the variance even when the expectation is unchanged.
status: ready
order: 0
theory:
- probability
- random-matrices
library_algorithm: girard-hutchinson
library_results: false
result_ids:
- girard-hutchinson-tail
- girard-hutchinson-unbiased
- girard-hutchinson-variance
- hutchinson-variance-gaussian
- hutchinson-variance-rademacher
- rademacher-probe-optimality
---

The probe law determines the variance even when the expectation is unchanged. The Gaussian and Rademacher results distinguish these cases.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

{{ statement:girard-hutchinson-unbiased }}

## Further results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
