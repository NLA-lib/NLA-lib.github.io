---
uid: 045803bd-1a4d-428b-ac4e-bca769734779
kind: analysis
id: bounds
algorithm: nystrom-bki
title: Nyström block Krylov error
summary: Krylov enrichment permits polynomial filtering of the spectrum.
status: ready
order: 0
theory:
- krylov-spaces
- random-matrices
library_algorithm: nystrom-bki
library_results: false
result_ids:
- nysbki-gapless-error
- nysbki-gapped-error
- nystrom-bki-simulated-block
---

Krylov enrichment permits polynomial filtering of the spectrum. Simulated blocks help explain the role of the starting width.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

The two expectation bounds are upper bounds on the expected spectral error, not its square, for a real positive-semidefinite $\mathbf{A}$ of order $n$ and an $n\times\ell$ start block $\mathbf{X}$ with independent standard normal entries.

{{ statement:nysbki-gapped-error }}

{{ statement:nysbki-gapless-error }}

{{ statement:nystrom-bki-simulated-block }}

The same result groups contain a relative form of the gapless bound with a factor $(1+\varepsilon)^2$ and forms that give a sufficient depth; they are in the Library.

## Further results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
