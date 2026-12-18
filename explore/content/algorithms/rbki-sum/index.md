---
uid: 288eeff9-85fd-43d3-96cb-76142dcf479d
kind: algorithm
id: rbki-sum
title: Two-space block Krylov (BCW)
summary: Combine a narrow, deep Krylov sketch with a wide, shallow sketch for cube-root accuracy dependence.
status: ready
order: 12.75
families:
- block-krylov-methods
theory:
- krylov-spaces
- random-matrices
- best-rank-approximation
- randomized-low-rank-theory
library_algorithm: rbki-sum
library_results: false
uses:
- rbki
search_aliases:
- BCW
- BKW
- Bakshi Clarkson Woodruff
- two-space block Krylov
- two-block Krylov
- rbkiSum
- cube-root low-rank approximation
implementation_groups:
- title: Two-space block Krylov
  summary: Draw two independent sketches before the first query. Return two low-rank factors.
  implementations:
  - gaussian
  - batched
  execution_labels:
    gaussian: Gaussian tape
    batched: Supplied sketches
- title: Two-space block Krylov with late truncation
  summary: Draw two independent sketches before the first query. Return two low-rank factors.
  implementations:
  - truncated-gaussian
  - truncated-batched
  execution_labels:
    truncated-gaussian: Gaussian tape
    truncated-batched: Supplied sketches
---

Two-space block Krylov combines a narrow, deep Krylov sketch with a wider, shallower one. Its relative-error bounds have cube-root dependence on the accuracy parameter. BCW refers to Bakshi, Clarkson and Woodruff, whose [low-rank approximation method](/explore/references/#reference-BakshiClarksonWoodruff2022) motivates this construction.

The library analyzes a variant that projects onto the **sum of the two spaces**, represented by `NLAlib.rbkiSum`. The paper selects one of two runs using estimated singular values. The guarantees below concern the combined-space output.

## Implementations

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Definition and outputs

{{ statement:bcw-definition }}

The untruncated projection can have rank larger than the target $k$. The Frobenius and large-$p$ bounds below concern its rank-$k$ truncation; the small-$p$ bound uses the two-sided output defined above. Each has rank at most $k$.

## Components

{{ generated:components }}

## Mathematical background

{{ generated:theory }}

## Family

{{ generated:families }}

## Appears under these tasks

{{ generated:task-membership }}
