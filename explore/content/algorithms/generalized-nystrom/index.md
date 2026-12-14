---
uid: 3754524a-e38c-5e50-b4d9-07f9fb0306f5
kind: algorithm
id: generalized-nystrom
title: Generalized Nyström (GN)
summary: Use two sketches to construct a low-rank approximation of a general matrix.
status: outline
order: 15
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
families:
- generalized-nystrom-methods
search_aliases:
- GN
- generalized Nystrom
- generalised Nystrom
- two-sided sketch approximation
implementation_groups:
- title: Generalized Nyström
  summary: Draw two independent sketches before the first query. Return two low-rank factors.
  implementations:
  - gaussian
  - batched
  execution_labels:
    gaussian: Gaussian tape
    batched: Supplied sketches
---

Use two sketches to construct a low-rank approximation of a general matrix.

## Implementations

{{ generated:implementations }}

## Definition

{{ statement:nlalib-generalizednystrom-a93c5a2a }}



## Mathematical guarantees

{{ statement:generalized-nystrom-expected-error }}

## Further results

{{ generated:results }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}

## Family

{{ generated:families }}
