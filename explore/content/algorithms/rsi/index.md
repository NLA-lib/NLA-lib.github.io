---
uid: 548bc2ae-2bb8-53e8-a891-e1a81aa3c73f
kind: algorithm
id: rsi
title: Randomized subspace iteration (RSI)
summary: Apply power iterations to the sketch, then project the matrix onto its range.
status: outline
order: 11
families:
- subspace-iteration-methods
theory:
- matrix-polynomials
- random-matrices
- randomized-low-rank-theory
library_algorithm: rsi
uses:
- randomized-svd
search_aliases:
- RSI
- power iteration range finder
- randomized power iteration
library_results: false
implementation_groups:
- title: Subspace iteration
  summary: Draw the starting block before the first query. Return two low-rank factors.
  implementations:
  - gaussian
  - batched
  execution_labels:
    gaussian: Gaussian tape
    batched: Supplied sketch
---

Apply power iterations to the sketch, then project the matrix onto its range. This page concerns the untruncated projection. Its rank-$r$ truncation is a different output with its own statements, on the [late-truncated RSI](/explore/algorithms/late-truncated-rsi/) page.

## Implementations

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Definition

{{ statement:randomized-subspace-iteration-90f9c5f5 }}

The library states its results for the range finder applied to the powered test matrix; $\mathsf{rsi}$ is this page's name for that matrix. Singular values are indexed from zero, $\sigma_0\ge\sigma_1\ge\cdots$, so the best rank-$r$ spectral error is $\sigma_r$, and $[\mathbf{A}]_r$ denotes the rank-$r$ truncated singular-value decomposition. For a head index $h$ and a tail index $t$, the relative gap is $\gamma=(\sigma_h-\sigma_t)/(\sigma_h+\sigma_t)$, with $\gamma=0$ when both singular values vanish.

## Components

{{ generated:components }}

## Used by other algorithms

{{ generated:applications }}

## Mathematical background

{{ generated:theory }}

## Family

{{ generated:families }}

## Appears under these tasks

{{ generated:task-membership }}
