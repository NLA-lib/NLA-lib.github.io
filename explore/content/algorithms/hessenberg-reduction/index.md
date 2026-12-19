---
uid: eb30ba19-32ec-567b-a35e-b78f55187d13
kind: algorithm
id: hessenberg-reduction
title: Hessenberg reduction
summary: Reduce a square matrix to upper Hessenberg form; exact Householder theory and stored bottom-up scalar programs.
status: ready
library_algorithm: hessenberg-reduction
library_results: false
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

## Mathematical analyses

{{ generated:analyses }}

## Exact top-down construction

{{ statement:nlalib-hessenbergreduction-21c93d07 }}

The Householder construction clears columns from the top and fixes the **first** coordinate. Its `hessenbergReduction` definition is noncomputable mathematical data, rather than a stored Ops program. It is related to [Householder QR](/explore/algorithms/householder-qr/) through reflector operations, but performs similarities on both sides rather than a QR factorization.

## Role in an eigensolver

The [dense Schur pipeline](/explore/algorithms/qr-iteration/implementations/dense-schur/) uses the stored bottom-up reduction with an accumulator before its Hessenberg shifted-QR stages. Hessenberg reduction alone does not compute eigenvalues or a triangular Schur form.

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}
