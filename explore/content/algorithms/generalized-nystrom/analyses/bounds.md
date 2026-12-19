---
uid: e77a7154-8005-4d98-bd38-27e60c5969be
kind: analysis
id: bounds
algorithm: generalized-nystrom
title: Generalized Nyström approximation error
summary: The two sketches play different roles in the expectation and tail bounds.
status: ready
order: 0
theory:
- pseudoinverses
- random-matrices
- randomized-low-rank-theory
library_algorithm: generalized-nystrom
library_results: false
result_ids:
- generalized-nystrom-expected-error
- generalized-nystrom-tail
- generalized-nystrom-lower-bound
---

The two sketches play different roles in the expectation and tail bounds. Check independence and oversampling before applying either bound.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

{{ statement:generalized-nystrom-expected-error }}

## Further results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
