---
uid: c22f4e11-14ed-4adf-8213-d996be6ed3db
kind: analysis
id: bounds
algorithm: early-and-late-truncated-rsvd
title: Two truncations and the lifted approximation
summary: Early truncation selects a subspace.
status: ready
requires_certificate: NLAlib.LowRank.Oracle.rangeProjector_leading
order: 0
theory:
- singular-values
- random-matrices
- best-rank-approximation
---

Early truncation selects a subspace. Late truncation seeks a best low-rank fit inside that subspace.

::: theorem decl:NLAlib.LowRank.Oracle.rangeProjector_leading name="Selected range"
For a real sketch $\mathbf Y$, multiplying by its leading $s$ right singular vectors gives the same range projector as truncating $\mathbf Y$ to rank $s$.
:::

::: theorem decl:NLAlib.LowRank.Oracle.best_lift name="Best approximation in the selected range"
Write the projected matrix as $\mathbf U\mathbf R$. With $\mathbf Q$ the left singular factor of $\mathbf U$ used by the library, $\mathbf Q[\mathbf Q^{\mathsf{T}}\mathbf U\mathbf R]_k$ is a best rank-$k$ approximation to $\mathbf U\mathbf R$.
:::

A bound relative to the original matrix also requires control of the first projection.

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
