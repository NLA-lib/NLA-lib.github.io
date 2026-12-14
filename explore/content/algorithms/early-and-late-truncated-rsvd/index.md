---
uid: a7ef85f3-8d99-560f-8f10-4858a547bfcf
kind: algorithm
id: early-and-late-truncated-rsvd
title: Early-and-late-truncated RSVD
summary: Select a reduced sketch range, then truncate the projected matrix to the target rank.
status: outline
families:
- rsvd-type-methods
theory:
- singular-values
- random-matrices
- best-rank-approximation
implementation_groups:
- title: Randomized SVD with two rank caps
  summary: Draw the starting block before the first query. Return two low-rank factors.
  implementations:
  - gaussian
  - standard
  execution_labels:
    gaussian: Gaussian tape
    standard: Supplied sketch
---

{{ statement:early-and-late-truncation-200f4a3a }}

When $s=k$, the projected matrix already has rank at most $k$, so the final truncation does not change it. With $s>k$, the two truncations serve distinct purposes.

## Implementations

{{ generated:implementations }}

## Mathematical guarantees

A reviewed analysis combining subspace selection and final truncation will be curated here. This outline does not assert a new checked guarantee for the combined method.




## Mathematical background

{{ generated:theory }}

## Family

{{ generated:families }}

## Appears under these tasks

{{ generated:task-membership }}
