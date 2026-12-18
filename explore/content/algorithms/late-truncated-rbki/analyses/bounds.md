---
uid: bac1e019-88e9-4349-b41d-88b81d0f5a18
kind: analysis
id: bounds
algorithm: late-truncated-rbki
title: Truncated block Krylov error bounds
summary: The norm, block width and spectral gap determine which error estimate applies after truncation.
status: ready
order: 0
theory:
- krylov-spaces
- random-matrices
- best-rank-approximation
- randomized-low-rank-theory
result_ids:
- rbki-frobenius-error
- rbki-schatten-error
- rbki-single-vector-gapless-error
- rbki-any-block-gapless-error
---

The norm, block width and spectral gap determine which error estimate applies after truncation.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

These are upper bounds for a real matrix $\mathbf{A}$ with $n$ columns and a start block with independent standard normal entries. Where the library also states a bound for the untruncated projection, the truncated output satisfies it with the same right side.

### Blocks wider than the target rank

Here $\mathbf{X}$ is $n\times\ell$ with $t+2\le\ell$ or $r+2\le\ell$, and the bounds are in expectation.

{{ statement:nlalib-integral-specnorm-sub-truncatedsvd-rbki-sq-le-singulargapratio-of-haslaw-gaussianmatrix }}

{{ statement:nlalib-integral-frobnorm-sub-truncatedsvd-rbki-sq-le-singulargapratio-of-haslaw-gaussianmatrix }}

{{ statement:nlalib-integral-specnorm-sub-truncatedsvd-rbki-sq-le-one-add-sq-mul-of-haslaw-gaussianmatrix }}

{{ statement:nlalib-exists-forall-integral-specnorm-sub-truncatedsvd-rbki-sq-le-of-haslaw-gaussianmatrix }}

### Block sizes below the target rank

These are tail bounds for narrow start blocks, down to a single start vector. They assume a relative gap $\Delta$ among the leading singular values and a depth at least the number of those singular values.

{{ statement:nlalib-measurereal-specnorm-sub-truncatedsvd-rbki-sq-gt-le-of-haslaw-gaussianvector }}

{{ statement:rbki-single-vector-gapless-error }}

{{ statement:nlalib-measurereal-specnorm-sub-truncatedsvd-rbki-sq-gt-le-of-haslaw-gaussianmatrix }}

{{ statement:rbki-any-block-gapless-error }}

## Further results

For a late-truncated output $B$ of rank at most $k$, the Frobenius result bounds the expected squared error of $B$. The Schatten result for $1\le p\le 2$ bounds the expected $p$th power of the error of $A P$, where $P$ projects onto the row space of $B$.

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
