---
uid: 29e977da-1a9b-5908-afc9-1bacd122a759
kind: algorithm
id: nystrom
title: Nyström approximation
summary: Approximate a positive-semidefinite matrix using sampled or sketched columns.
status: outline
order: 14
theory:
- pseudoinverses
- random-matrices
- randomized-low-rank-theory
library_algorithm: nystrom
library_results: false
result_ids:
- nystrom-structural-bound
- nystrom-helps
- randomized-nystrom-expected-error
- randomized-nystrom-tail
- randomized-nystrom-lower-bound
- nystrom-two-eigenvalue-instance
implementation_groups:
- title: Nyström
  summary: Draw the starting block before the first query. Return two low-rank factors.
  implementations:
  - gaussian
  - batched
  execution_labels:
    gaussian: Gaussian tape
    batched: Supplied sketch
- title: Nyström with late truncation
  summary: Draw the starting block before the first query. Return two low-rank factors.
  implementations:
  - truncated-gaussian
  - truncated-batched
  execution_labels:
    truncated-gaussian: Gaussian tape
    truncated-batched: Supplied sketch
---

Approximate a positive-semidefinite matrix using sampled or sketched columns.

## Implementations

{{ generated:implementations }}

## Definition

{{ statement:nlalib-nystrom-254f7f6f }}



## Mathematical guarantees

{{ statement:randomized-nystrom-expected-error }}

## Further results

{{ generated:results }}

## Used by other algorithms

{{ generated:applications }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}
