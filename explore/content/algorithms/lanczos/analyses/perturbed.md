---
uid: 1f66526a-b68c-4e78-a098-fba6a1fd0087
kind: analysis
id: perturbed
algorithm: lanczos
title: Perturbed Lanczos
summary: Local rounding errors, loss of orthogonality and backward error for the three-term recurrence.
status: ready
order: 1
theory: [finite-precision-krylov, spectral-theory]
---

Each step can be accurate even when distant columns of the computed basis have become nearly parallel. The analysis separates the local recurrence error from the accumulated loss of orthogonality.

## Run assumptions

Write $\mathbf{H}$ for the real symmetric operator, $\mathbf{V}_k$ for the computed basis and $\mathbf{T}_k$ for its tridiagonal coefficients. Here $k$ is the positive number of completed steps. The [run model](/explore/library/declarations/NLAlib.LanczosRun/) bounds the errors of individual products, updates, dot products and normalizations by their own scales times $\varepsilon$. Each implementation supplies a value of $\varepsilon$ from its operation contracts.

## Local errors and orthogonality

The recurrence defect measures the difference between $\mathbf{H}\mathbf{V}_k$ and the three-term expansion, including its final coupling. Adjacent columns remain nearly orthogonal. The Gram matrix records correlations across the whole run.

{{ statement:entry-38c71f67-f044-51f6-8726-81dc71f88857 }}

{{ statement:entry-62279fc0-cdb5-5913-9371-98376f572a0c }}

{{ statement:entry-65abc507-e8cf-5e41-827a-352622e11905 }}

{{ statement:entry-d60634b6-f86a-5518-9670-4b6d17864b74 }}

## Backward error

A larger space with repeated copies of $\mathbf{H}$ allows the computed coefficients to be compared with an exact recurrence even when the original basis has lost orthogonality. The second backward bound simplifies the dependence on the run length under a stronger precision condition.

{{ statement:entry-0ad594f9-c3a8-54c2-a059-a31abe43cc24 }}

{{ statement:entry-cc4fd654-a458-540f-a1ea-5fae3f6ca7c3 }}

{{ statement:entry-cdcba4a1-cbd7-5bbf-8065-4a1a1b41972b }}

## Spectral measure

A spectral measure weights each eigenvalue by the squared projection of the starting direction onto its eigenspace. Comparing these measures controls weighted averages even when individual Ritz values repeat.

{{ statement:entry-b3c6efe3-cf1e-571d-86b8-2112fc6f6cf7 }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
