---
uid: 89dc3e63-d4a8-43ce-8f83-561ea3b8e47b
kind: analysis
id: bounds
algorithm: filtered-randomized-svd
title: Filtered range approximation
summary: The expected error depends on how the filter weights the leading and trailing singular directions.
status: ready
order: 0
theory:
- polynomial-approximation
- random-matrices
library_algorithm: filtered-rsvd
library_results: false
result_ids:
- filtered-range-finder-bound
---

The expected error depends on how the filter weights the leading and trailing singular directions.

{{ statement:nlalib-integral-specnorm-sub-rsvd-aeval-sq-le-of-haslaw-gaussianmatrix }}

## Further results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
