---
uid: 6dd24d13-5bb0-4866-8c5d-a369e57fcefb
kind: analysis
id: bounds
algorithm: late-truncated-generalized-nystrom
title: Late truncation in generalized Nyström
summary: The expected error of the truncated approximation and a lower bound describe the effect of the final rank constraint.
status: ready
order: 0
theory:
- pseudoinverses
- random-matrices
- best-rank-approximation
- sketching-theory
- randomized-low-rank-theory
result_ids:
- tgn-expected-error
- truncated-gn-lower-bound
---

The expected error of the truncated approximation and a lower bound describe the effect of the final rank constraint.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

{{ statement:nlalib-integral-frobnorm-sub-truncatedsvd-generalizednystrom-sq-le-one-add-of-haslaw-gaussianmatrix-of-truncatedgeneralizednystromrangedim-le }}

{{ statement:truncated-gn-lower-bound }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
