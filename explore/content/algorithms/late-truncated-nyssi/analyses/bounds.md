---
uid: b3343b36-fd88-41f8-a53a-87d5b597eed7
kind: analysis
id: bounds
algorithm: late-truncated-nyssi
title: Late truncation after Nyström subspace iteration
summary: A spectral gap controls the expected nuclear-norm error after truncation to the requested rank.
status: ready
order: 0
theory:
- matrix-polynomials
- random-matrices
- best-rank-approximation
---

A spectral gap controls the expected nuclear-norm error after truncation to the requested rank.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

The library states the truncated output in the nuclear norm, with a gap. These are upper bounds for a real positive-semidefinite $\mathbf{A}$ of order $n$, an $n\times\ell$ test matrix $\mathbf{X}$ with independent standard normal entries, and every number of power steps $p\ge0$.

{{ statement:matrix-possemidef-integral-nuclearnorm-sub-truncatedsvd-nystrom-pow-mul-le-singulargapratio-of-haslaw-gaussianmatrix }}

{{ statement:nlalib-exists-forall-integral-nuclearnorm-sub-truncatedsvd-nystrom-pow-mul-le-of-singulargapratio-pos-of-haslaw-gaussianmatrix }}

## Scope

The library has no gapless statement and no spectral-norm statement for this truncated output.

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
