---
uid: eb30ba19-32ec-567b-a35e-b78f55187d13
kind: algorithm
id: hessenberg-reduction
title: Hessenberg reduction
summary: Reduce a square matrix to upper Hessenberg form; exact Householder theory and stored bottom-up scalar programs.
status: ready
library_algorithm: hessenberg-reduction
library_results: false
result_ids:
- hessenberg-reduction
theory:
- spectral-theory
- matrix-factorization-theory
search_aliases:
- Hessenberg reduction
---

Hessenberg reduction changes a dense square eigenproblem into a structured one by unitary similarity. An upper Hessenberg matrix has zeros below its first subdiagonal. The library contains an exact top-down Householder construction and a different bottom-up stored program based on adjacent Givens similarities.

## Implementations

{{ generated:implementations }}

The bottom-up program records a rotation log and fixes the **last** coordinate in its associated exact unitary. The accumulator variant also replays that log into a separate stored matrix, with a relative error bound. Their rounded guarantees belong to those particular listings, rather than to the top-down mathematical construction.

## Exact top-down construction

{{ statement:nlalib-hessenbergreduction-21c93d07 }}

The Householder construction clears columns from the top and fixes the **first** coordinate. Its `hessenbergReduction` definition is noncomputable mathematical data, rather than a stored Ops program. It is related to [Householder QR](/explore/algorithms/householder-qr/) through reflector operations, but performs similarities on both sides rather than a QR factorization.

::: theorem decl:NLAlib.hasOrthonormalCols_hessenbergReduction_fst name="Exact unitary factor"
For every real or complex square input, the first component $Q$ has orthonormal columns.
:::

::: theorem decl:NLAlib.hessenbergReduction_snd_eq_conjTranspose_mul_mul name="Exact similarity"
The second component is $H=Q^{\mathsf H}AQ$.
:::

::: theorem decl:NLAlib.isUpperHessenberg_hessenbergReduction_snd name="Upper Hessenberg form"
The exact Householder construction produces $H_{ij}=0$ whenever $j+1<i$, for every square input, without a rank or nonsingularity assumption.
:::

## Role in an eigensolver

The [dense Schur pipeline](/explore/algorithms/qr-iteration/implementations/dense-schur/) uses the stored bottom-up reduction with an accumulator before its Hessenberg shifted-QR stages. Hessenberg reduction alone does not compute eigenvalues or a triangular Schur form.

## Results

{{ generated:results }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}
