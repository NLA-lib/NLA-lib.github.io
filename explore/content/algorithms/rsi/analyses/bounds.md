---
uid: 0acdd18a-51f4-4e9b-b9e5-433b67f57c6f
kind: analysis
id: bounds
algorithm: rsi
title: Randomized subspace iteration error
summary: The number of power steps controls how strongly the sampled range favors the leading singular directions.
status: ready
order: 0
theory:
- matrix-polynomials
- random-matrices
- randomized-low-rank-theory
library_algorithm: rsi
library_results: false
result_ids:
- rsi-gapped-error
- rsi-gapless-error
---

The number of power steps controls how strongly the sampled range favors the leading singular directions.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

These are upper bounds on the expected squared error for a real matrix $\mathbf{A}$ with $n$ columns, an $n\times\ell$ test matrix $\mathbf{X}$ with independent standard normal entries, and every number of power steps $p\ge0$.

{{ statement:rsi-gapped-error }}

{{ statement:nlalib-integral-frobnorm-sub-rsvd-pow-mul-sq-le-singulargapratio-of-haslaw-gaussianmatrix }}

{{ statement:rsi-gapless-error }}

{{ statement:nlalib-integral-specnorm-sub-rsvd-pow-mul-sq-le-one-add-sq-mul-of-haslaw-gaussianmatrix }}

The same result groups contain a form in every unitarily invariant norm for the Gram residual and forms that give a sufficient number of power steps for a relative accuracy $\varepsilon$; they are in the Library. The gapped bounds are proved through the [filtered range finder](/explore/algorithms/filtered-randomized-svd/) with the monomial filter $\lambda^p$.

## Further results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
