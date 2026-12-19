---
uid: 24e22d5f-b866-4c9e-b97d-9a963455d400
kind: analysis
id: bounds
algorithm: rbki
title: Block Krylov error and block size
summary: The approximation depends on both the polynomial degree and the number of starting vectors.
status: ready
order: 0
theory:
- krylov-spaces
- random-matrices
- randomized-low-rank-theory
- complexity-lower-bounds
library_algorithm: rbki
library_results: false
result_ids:
- rbki-gapped-error
- rbki-gapless-error
- rbki-simulated-block
- rbki-block-monotonicity
- rbki-single-vector-structural-error
- rbki-single-vector-gapped-error
- rbki-any-block-gapped-error
- rbki-multiplicity-lower-bound
---

The approximation depends on both the polynomial degree and the number of starting vectors. Multiplicities can limit what a narrow block captures.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

These are upper bounds on the expected squared error for a real matrix $\mathbf{A}$ with $n$ columns and an $n\times\ell$ start block $\mathbf{X}$ with independent standard normal entries. They require a block wider than the tail index, $t+2\le\ell$ or $r+2\le\ell$. The gapped bounds are proved by comparing the block Krylov range with the range of a polynomially [filtered sketch](/explore/algorithms/filtered-randomized-svd/).

{{ statement:rbki-gapped-error }}

{{ statement:nlalib-integral-frobnorm-sub-rbki-sq-le-singulargapratio-of-haslaw-gaussianmatrix }}

{{ statement:rbki-gapless-error }}

{{ statement:nlalib-integral-specnorm-sub-rbki-sq-le-one-add-sq-mul-of-haslaw-gaussianmatrix }}

The same result groups contain a form in every unitarily invariant norm for the Gram residual and forms that give a sufficient depth $q$ for a relative accuracy $\varepsilon$; they are in the Library.

## Block sizes below the target rank

The statements in this section hold for narrow start blocks, down to a single start vector. The tail bounds assume a relative gap $\Delta$ among the leading singular values and a depth $q$ at least the number of those singular values; the expectation bounds above need no gap $\Delta$ but a block of at least $t+2$ or $r+2$ columns.

{{ statement:rbki-simulated-block }}

{{ statement:rbki-block-monotonicity }}

{{ statement:nlalib-measurereal-specnorm-sub-rbki-sq-gt-le-of-haslaw-gaussianvector }}

{{ statement:nlalib-measurereal-specnorm-sub-rbki-sq-gt-le-of-haslaw-gaussianmatrix }}

The deterministic bounds for a given start vector and a polynomial filter, in the spectral and Frobenius norms, and the exactness of the single-vector iteration at depth $q\ge t$ for a matrix of rank at most $t$ with $\sigma_0>\sigma_1>\cdots>\sigma_{t-1}$, are listed under Further results with their complete hypotheses.

## Lower bound

The following is a lower bound on the error of this particular method, not an upper guarantee. It holds for every start block of a given width, so it is not a statement about a random block.

{{ statement:rbki-multiplicity-lower-bound }}

## Further results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
