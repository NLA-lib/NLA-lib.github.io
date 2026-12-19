---
uid: de18e662-7d59-4b93-94d0-cbbeae1af1d1
kind: analysis
id: bounds
algorithm: stein-doubling
title: Error from the Stein residual
summary: The first omitted matrix power determines the residual after each doubling step.
status: ready
order: 0
theory:
- matrix-equations
- matrix-norms
result_prefixes:
- stein-doubling
---

After $k$ steps, $\mathbf{P}_k=\mathbf{A}^{2^k}$ and $\mathbf{X}_k$ sums the first $2^k$ terms of the series. Substituting this partial sum cancels all but one term in the residual,
$$
\mathbf{Q}-\mathbf{X}_k+\mathbf{A}\mathbf{X}_k\mathbf{A}^{\mathsf{H}}
=\mathbf{P}_k\mathbf{Q}\mathbf{P}_k^{\mathsf{H}}.
$$
When $\|\mathbf{A}\|_2\le q<1$, the error in any unitarily invariant norm is at most the norm of this residual divided by $1-q^2$.

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
