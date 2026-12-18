---
uid: 1d9144e5-9bd3-5d13-8cd3-752d49b044b0
kind: algorithm
id: late-truncated-nyssi
title: Late-truncated NysSI
summary: Complete Nyström subspace iteration, then truncate the output to the target rank.
status: outline
order: 17.5
families:
- subspace-iteration-methods
theory:
- matrix-polynomials
- random-matrices
- best-rank-approximation
search_aliases:
- truncated NysSI
- truncated Nyström subspace iteration
uses:
- nyssi
implementation_groups:
- title: Nyström subspace iteration with late truncation
  summary: Draw the starting block before the first query. Return two low-rank factors.
  implementations:
  - gaussian
  - batched
  execution_labels:
    gaussian: Gaussian tape
    batched: Supplied sketch
---

{{ statement:late-truncated-nystr-m-subspace-iteration-21bd0b0f }}

Singular values are indexed from zero, $\sigma_0\ge\sigma_1\ge\cdots$; for a positive-semidefinite matrix they are its eigenvalues. $\|\cdot\|_*$ denotes the nuclear norm. Statements about the untruncated approximation are on the [Nyström subspace iteration](/explore/algorithms/nyssi/) page.

## Implementations

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Components

{{ generated:components }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}

## Family

{{ generated:families }}
