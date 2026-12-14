---
uid: 60043d73-d58f-5984-8d14-c49c98fa0187
kind: algorithm
id: early-truncated-generalized-nystrom
title: Early-truncated GN
summary: Truncate the range sketch before completing the two-sided approximation.
status: outline
families:
- generalized-nystrom-methods
theory:
- pseudoinverses
- random-matrices
- best-rank-approximation
- sketching-theory
- randomized-low-rank-theory
search_aliases:
- ETGN
- early truncated GN
- early truncated generalized Nystrom
result_ids:
- etgn
implementation_groups:
- title: Generalized Nyström with early truncation
  summary: Draw two independent sketches before the first query. Return two low-rank factors.
  implementations:
  - gaussian
  - batched
  execution_labels:
    gaussian: Gaussian tape
    batched: Supplied sketches
---

Early-truncated generalized Nyström (ETGN) selects the smaller range from the sketch before completing the two-sided approximation.

{{ statement:nlalib-earlytruncatedgeneralizednystrom-cdd691bb }}

## Implementations

{{ generated:implementations }}

## Mathematical guarantees

{{ statement:etgn }}

## Further results

{{ generated:results }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}

## Family

{{ generated:families }}
