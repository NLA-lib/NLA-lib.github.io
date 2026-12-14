---
uid: 091a6f81-4f69-5d94-8c72-f8c713b90a09
kind: algorithm
id: early-truncated-rsvd
title: Early-truncated RSVD
summary: Truncate the sketch first, then project the matrix onto that smaller range.
status: outline
families:
- rsvd-type-methods
theory:
- singular-values
- random-matrices
- best-rank-approximation
- sketching-theory
- randomized-low-rank-theory
result_ids:
- early-truncation-structural-bound
- early-truncation-pcp-bound
- early-truncated-rsvd-lower-bound
- etrsvd
library_results: false
implementation_groups:
- title: Randomized SVD with early truncation
  summary: Draw the starting block before the first query. Return two low-rank factors.
  implementations:
  - gaussian
  - standard
  execution_labels:
    gaussian: Gaussian tape
    standard: Supplied sketch
---

{{ statement:nlalib-earlytruncatedrsvd-a10be3ad }}

## Implementations

{{ generated:implementations }}

## Mathematical guarantees

Early truncation needs control of how the sketch preserves useful subspaces and projection costs. Its bounds belong here, separately from late truncation's error decomposition. The existing structural and projection-cost results are linked below.

{{ generated:results }}




## Mathematical background

{{ generated:theory }}

## Family

{{ generated:families }}

## Appears under these tasks

{{ generated:task-membership }}
