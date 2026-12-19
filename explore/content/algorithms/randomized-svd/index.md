---
uid: 0eae966e-5653-5752-9afb-1a4bd29f3029
kind: algorithm
id: randomized-svd
title: Range-finder approximation (RSVD)
summary: Project the matrix onto the full range of its sketch.
status: outline
order: 10
theory:
- singular-values
- random-matrices
- best-rank-approximation
- randomized-low-rank-theory
library_algorithm: randomized-svd
families:
- rsvd-type-methods
library_results: false
search_aliases:
- randomized range finder
- RSVD
implementation_groups:
- title: Randomized SVD
  summary: Draw the starting block before the first query. Return two low-rank factors.
  implementations:
  - gaussian
  - ordinary
  execution_labels:
    gaussian: Gaussian tape
    ordinary: Supplied sketch
---

Let $\mathbf{Y}=\mathbf{A}\mathbf\Omega$ and let $\mathbf{P}_{\mathbf{Y}}$ be the orthogonal projector onto its range.

{{ statement:nlalib-rsvd-15e6c9dc }}

## Implementations

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Used by other algorithms

{{ generated:applications }}

## Mathematical background

{{ generated:theory }}

## Family

{{ generated:families }}

## Appears under these tasks

{{ generated:task-membership }}
