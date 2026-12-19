---
uid: 593025ca-07a4-49ba-93d4-0cd0c05bcd2e
kind: analysis
id: perturbed
algorithm: conjugate-gradient
title: Perturbed CG
summary: How local errors affect convergence, the true residual and stopping estimates.
status: ready
order: 1
theory: [finite-precision-krylov, spectral-theory]
---

A rounded CG run updates its own residual. As errors accumulate, that vector can differ from the residual of the returned iterate. The analysis controls both the energy error and this discrepancy.

## Perturbed recurrence

The [CG run model](/explore/library/declarations/NLAlib.CGRun/) starts from $\mathbf x_0=\mathbf 0$ and $\mathbf r_0=\mathbf p_0=\mathbf b$. It records $k\ge1$ completed steps, with no earlier stop. For example, the product and residual update have the form

$$\mathbf s_j=\mathbf A\mathbf p_j+\mathbf e^s_j,\qquad
\mathbf r_{j+1}=\mathbf r_j-\gamma_j\mathbf s_j+\mathbf e^r_j.$$

The parameter $\varepsilon$ bounds the local errors under the model's separate scaling rules for products, dot products, divisions and vector updates. Each implementation must establish those bounds for its own operations. Here $k$ counts completed steps, which can be fewer than the requested cap.

## Energy convergence

Suppose $\mathbf A$ is real symmetric with spectrum in $[a,a']$, where $a>0$. Write $\kappa=a'/a$. Under the precision condition below, the error bound combines geometric decay with two additive terms that depend on the local errors.

{{ statement:entry-00e83819-1eb1-5eae-84d4-ff117f645f97 }}

The proof compares the recurrence with an exact problem on a larger space. The backward error measures the distance of its matrix from a block diagonal matrix with copies of $\mathbf A$.

{{ statement:entry-bf6b9310-93d0-5958-b9d8-7275821072bc }}

## Residual gap and attainable accuracy

The gap is $\mathbf b-\mathbf A\mathbf x_j-\mathbf r_j$. Even when the stored residual vanishes, the true residual can equal a nonzero gap.

{{ statement:entry-6767bb9a-026f-5710-bd11-a09a4dd7074d }}

{{ statement:entry-8dbe8fda-2215-54d7-bd9c-c7ef4e103b28 }}

{{ statement:entry-39557fa9-2841-5d3e-911e-23bdfea4778f }}

## Energy estimates and stopping

{{ statement:entry-e8e684bb-eddc-50eb-838e-041ca826629e }}

{{ statement:entry-3d90708e-a3e4-54b9-853a-c88e3efbc832 }}

{{ statement:entry-8233784b-c268-54a7-a213-7fd515bf6595 }}

{{ statement:entry-a28dc5e5-5ab2-5e77-b374-b16218f9b27b }}

{{ statement:entry-1fa42a52-effa-52f9-a1ed-2c7ce8a4be2c }}

## Spectral interval bounds

{{ statement:entry-5da0ca0a-493a-5fba-9898-00a2bbb35d60 }}

{{ statement:entry-d61b216e-bd47-5b26-86d3-d6ec43791566 }}

{{ statement:entry-69aa3732-d98a-5ff7-b089-1c5f1b2ba4df }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
