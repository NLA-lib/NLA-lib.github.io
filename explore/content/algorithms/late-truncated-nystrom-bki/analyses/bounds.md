---
uid: b3c26767-b6c9-42a5-864b-5585423a2f69
kind: analysis
id: bounds
algorithm: late-truncated-nystrom-bki
title: Late truncation after Nyström block Krylov iteration
summary: The retained Krylov space and the spectral gap control the nuclear-norm error of the final approximation.
status: ready
order: 0
theory:
- krylov-spaces
- random-matrices
- best-rank-approximation
---

The retained Krylov space and the spectral gap control the nuclear-norm error of the final approximation.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

The library states the truncated output in the nuclear norm, with a gap. These are upper bounds for a real positive-semidefinite $\mathbf{A}$ of order $n$ and an $n\times\ell$ start block $\mathbf{X}$ with independent standard normal entries.

{{ statement:matrix-possemidef-integral-nuclearnorm-sub-truncatedsvd-nystrombki-le-singulargapratio-of-haslaw-gaussianmatrix }}

{{ statement:nlalib-exists-forall-integral-nuclearnorm-sub-truncatedsvd-nystrombki-le-of-singulargapratio-pos-of-haslaw-gaussianmatrix }}

## Scope

The library has no gapless statement and no spectral-norm statement for this truncated output.

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
