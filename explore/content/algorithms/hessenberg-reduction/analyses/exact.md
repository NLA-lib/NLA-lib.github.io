---
uid: 4601f52e-3129-4844-ad9b-7e67201ab0f3
kind: analysis
id: exact
algorithm: hessenberg-reduction
title: Exact Hessenberg similarity
summary: Accumulating the transformations gives a unitary change of basis while enforcing zeros below the first subdiagonal.
status: ready
order: 0
theory:
- spectral-theory
- matrix-factorization-theory
library_algorithm: hessenberg-reduction
library_results: false
result_ids:
- hessenberg-reduction
---

Accumulating the transformations gives a unitary change of basis while enforcing zeros below the first subdiagonal.

::: theorem decl:NLAlib.hasOrthonormalCols_hessenbergReduction_fst name="Exact unitary factor"
For every real or complex square input, the first component $Q$ has orthonormal columns.
:::

::: theorem decl:NLAlib.hessenbergReduction_snd_eq_conjTranspose_mul_mul name="Exact similarity"
The second component is $H=Q^{\mathsf H}AQ$.
:::

::: theorem decl:NLAlib.isUpperHessenberg_hessenbergReduction_snd name="Upper Hessenberg form"
The exact Householder construction produces $H_{ij}=0$ whenever $j+1<i$, for every square input, without a rank or nonsingularity assumption.
:::

## Results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
