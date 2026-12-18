---
uid: 5c9cf030-bc6c-595a-ba8b-faf1fb88d09b
kind: algorithm
id: late-truncated-rbki
title: Late-truncated RBKI
summary: Complete randomized block Krylov iteration, then truncate the output to the target rank.
status: outline
order: 12.5
families:
- block-krylov-methods
theory:
- krylov-spaces
- random-matrices
- best-rank-approximation
- randomized-low-rank-theory
search_aliases:
- truncated RBKI
- truncated block Krylov iteration
- rank-r block Krylov approximation
uses:
- rbki
implementation_groups:
- title: Randomized block Krylov with late truncation
  summary: Draw the starting block before the first query. Return two low-rank factors.
  implementations:
  - gaussian
  - batched
  execution_labels:
    gaussian: Gaussian tape
    batched: Supplied sketch
---

{{ statement:late-truncated-rbki-100d7ac0 }}

Singular values are indexed from zero, $\sigma_0\ge\sigma_1\ge\cdots$, so the best rank-$r$ spectral error is $\sigma_r$. For a head index $h$ and a tail index $t$, the relative gap is $\gamma=(\sigma_h-\sigma_t)/(\sigma_h+\sigma_t)$, with $\gamma=0$ when both singular values vanish. Statements about the untruncated projection are on the [randomized block Krylov iteration](/explore/algorithms/rbki/) page.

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
