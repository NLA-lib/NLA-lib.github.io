---
uid: 1fccd6d6-77c8-5c75-a1cf-bb08f0e63771
kind: algorithm
id: late-truncated-rsvd
title: Late-truncated RSVD
summary: Project onto the sketch range, then truncate the resulting approximation.
status: outline
families:
- rsvd-type-methods
theory:
- singular-values
- random-matrices
- best-rank-approximation
- randomized-low-rank-theory
uses:
- randomized-svd
implementation_groups:
- title: Randomized SVD with late truncation
  summary: Draw the starting block before the first query. Return two low-rank factors.
  implementations:
  - gaussian
  - standard
  execution_labels:
    gaussian: Gaussian tape
    standard: Supplied sketch
---

{{ statement:late-truncated-rsvd-e8701eac }}

## Implementations

{{ generated:implementations }}

## Mathematical guarantees

{{ statement:nlalib-frobnorm-sub-truncatedsvd-rsvd-sq }}




## Components

{{ generated:components }}

## Mathematical background

{{ generated:theory }}

## Family

{{ generated:families }}

## Appears under these tasks

{{ generated:task-membership }}
