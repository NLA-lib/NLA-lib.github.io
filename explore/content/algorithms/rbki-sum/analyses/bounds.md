---
uid: 37c6f2ce-4715-4351-9176-2b254093be91
kind: analysis
id: bounds
algorithm: rbki-sum
title: Two-space Krylov bounds in Schatten norms
summary: The relevant choice of depths depends on the Schatten exponent.
status: ready
order: 0
theory:
- krylov-spaces
- random-matrices
- best-rank-approximation
- randomized-low-rank-theory
library_algorithm: rbki-sum
library_results: false
result_ids:
- rbki-sum-frobenius-error
- rbki-sum-schatten-error
- rbki-sum-schatten-tail
- rbki-sum-schatten-large-p-error
- rbki-sum-schatten-large-p-tail
---

The relevant choice of depths depends on the Schatten exponent. The analysis separates small exponents from dimension-free large-exponent estimates.

Apply each probability bound under its stated sampling law. For a routine supplied with fixed sketch or probe vectors, the law is an additional assumption on how those inputs were chosen.

## Gaussian starts

Let $\mathbf{A}$ be a real $m\times n$ matrix. Each start block $\mathbf{X}_i$ has independent standard normal entries; the two blocks need not be independent of one another. Write $\operatorname{OPT}_p=\|\mathbf{A}-[\mathbf{A}]_k\|_{S_p}$, with $\operatorname{OPT}_2$ the optimal Frobenius error. All explicit relative-error statements below assume $k\ge1$ and $0<\varepsilon\le1$.

## Frobenius and small Schatten exponents

{{ statement:bcw-frobenius-error }}

Choosing the smallest admissible $j$ and depths, the two runs require $O(k\varepsilon^{-1/3}\log(k/\varepsilon))$ products with $\mathbf{A}$ or $\mathbf{A}^{\mathsf{H}}$; forming the small final truncation is a separate computation. The bound has no spectral-gap assumption.

{{ statement:bcw-small-p-error }}

## Dimension-free large Schatten exponents

These bounds hold for every finite $p\ge2$. No matrix dimension occurs in the block-size or depth thresholds. Define $r=\lceil(p-2)/4\rceil$.

{{ statement:bcw-large-p-error }}

{{ statement:bcw-large-p-tail }}

{{ statement:bcw-asymptotic-depths }}

These guarantees bound the $p$-th power of the error. Their norm factor is $(1+\varepsilon)^{1/p}$. Setting $\varepsilon=p\eta$ gives a norm factor at most $e^\eta$ for $0<\eta\le1/p$; the depths retain the additive $p$ term from the filter degree.

The Library also contains a different large-$p$ tail bound for the norm threshold $(1+\varepsilon)\operatorname{OPT}_p$, with a matrix dimension inside its logarithms. It is included under Further results with its own hypotheses.

## Further results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
