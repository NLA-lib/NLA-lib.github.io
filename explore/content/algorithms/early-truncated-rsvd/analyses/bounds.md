---
uid: adcf6b9e-1d56-43ca-9d66-3207308435e7
kind: analysis
id: bounds
algorithm: early-truncated-rsvd
title: Early truncation in randomized SVD
summary: The structural bound isolates the effect of discarding sketch directions before projection.
status: ready
order: 0
theory:
- singular-values
- random-matrices
- best-rank-approximation
- sketching-theory
- randomized-low-rank-theory
library_results: false
result_ids:
- early-truncation-structural-bound
- early-truncation-pcp-bound
- early-truncated-rsvd-lower-bound
- etrsvd
---

The structural bound isolates the effect of discarding sketch directions before projection. The lower bound quantifies the resulting excess error.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

Early truncation needs control of how the sketch preserves useful subspaces and projection costs. Its bounds belong here, separately from late truncation's error decomposition. The existing structural and projection-cost results are linked below.

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
