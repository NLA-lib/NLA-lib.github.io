---
uid: 7ed46942-5a24-48f2-89fb-a5a9c83dcba0
kind: analysis
id: bounds
algorithm: nyssi
title: Nyström subspace iteration error
summary: Power steps weight the eigenspaces before sketching.
status: ready
order: 0
theory:
- matrix-polynomials
- random-matrices
library_algorithm: nyssi
library_results: false
result_ids:
- nyssi-gapped-error
- nyssi-gapless-error
---

Power steps weight the eigenspaces before sketching. The estimates distinguish a known spectral gap from a gapless spectrum.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

These are upper bounds on the expected spectral error, not its square, for a real positive-semidefinite $\mathbf{A}$ of order $n$, an $n\times\ell$ test matrix $\mathbf{X}$ with independent standard normal entries, and every number of power steps $p\ge0$.

{{ statement:nyssi-gapped-error }}

{{ statement:nyssi-gapless-error }}

The same result groups contain a relative form of the gapless bound with a factor $(1+\varepsilon)^2$ and forms that give a sufficient number of power steps; they are in the Library.

## Further results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
