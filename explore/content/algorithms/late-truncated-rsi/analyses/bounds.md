---
uid: ba7bef66-6b86-4614-843b-5b86c9cfbe34
kind: analysis
id: bounds
algorithm: late-truncated-rsi
title: Truncated subspace iteration error bounds
summary: Power iteration improves separation before truncation.
status: ready
order: 0
theory:
- matrix-polynomials
- random-matrices
- best-rank-approximation
- randomized-low-rank-theory
---

Power iteration improves separation before truncation. Separate estimates cover a known singular value gap and the gapless case.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

These are upper bounds on the expected squared error for a real matrix $\mathbf{A}$ with $n$ columns, an $n\times\ell$ test matrix $\mathbf{X}$ with independent standard normal entries, and every number of power steps $p\ge0$. The truncated output satisfies each bound with the same right side as the untruncated projection.

{{ statement:nlalib-integral-specnorm-sub-truncatedsvd-rsvd-pow-mul-sq-le-singulargapratio-of-haslaw-gaussianmatrix }}

{{ statement:nlalib-integral-frobnorm-sub-truncatedsvd-rsvd-pow-mul-sq-le-singulargapratio-of-haslaw-gaussianmatrix }}

{{ statement:nlalib-integral-specnorm-sub-truncatedsvd-rsvd-pow-mul-sq-le-one-add-sq-mul-of-haslaw-gaussianmatrix }}

{{ statement:nlalib-exists-forall-integral-specnorm-sub-truncatedsvd-rsvd-pow-mul-sq-le-of-haslaw-gaussianmatrix }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
