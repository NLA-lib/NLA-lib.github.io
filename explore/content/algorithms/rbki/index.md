---
uid: e23fd3b4-c660-5a30-87c5-0d2d00a7e80e
kind: algorithm
id: rbki
title: Randomized block Krylov iteration (RBKI)
summary: Project the matrix onto a block Krylov space generated from its sketch.
status: outline
order: 12
families:
- block-krylov-methods
theory:
- krylov-spaces
- random-matrices
- randomized-low-rank-theory
- complexity-lower-bounds
library_algorithm: rbki
uses:
- golub-kahan
search_aliases:
- RBKI
- block Krylov iteration
library_results: false
implementation_groups:
- title: Randomized block Krylov
  summary: Draw the starting block before the first query. Return two low-rank factors.
  implementations:
  - gaussian
  - batched
  execution_labels:
    gaussian: Gaussian tape
    batched: Supplied sketch
---

Project the matrix onto a block Krylov space generated from its sketch. This page concerns the untruncated projection. Its rank-$r$ truncation is a different output with its own statements, on the [late-truncated RBKI](/explore/algorithms/late-truncated-rbki/) page.

## Implementations

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Definition

{{ statement:nlalib-rbki-ce25720b }}

Singular values are indexed from zero, $\sigma_0\ge\sigma_1\ge\cdots$, so the best rank-$r$ spectral error is $\sigma_r$, and $[\mathbf{A}]_r$ denotes the rank-$r$ truncated singular-value decomposition. For a head index $h$ and a tail index $t$, the relative gap is

$$\gamma=\frac{\sigma_h-\sigma_t}{\sigma_h+\sigma_t},$$

with $\gamma=0$ when both singular values vanish.

## Components

The definition is a projection and prescribes no computation. The Golub–Kahan process computes factors whose product, in exact arithmetic, equals $\mathsf{rbki}(\mathbf{A},\mathbf\Omega,q)$; that identity is stated on the process page and the scope of its program on the implementation page.

{{ generated:components }}

## Used by other algorithms

{{ generated:applications }}

## Mathematical background

{{ generated:theory }}

## Family

{{ generated:families }}

## Appears under these tasks

{{ generated:task-membership }}
