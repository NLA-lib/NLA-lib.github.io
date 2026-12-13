---
uid: 6f920667-a2bc-5dee-a40c-0defe7ec59c2
kind: algorithm
id: qr-iteration
title: Hessenberg shifted QR (BGS)
summary: The shifted QR algorithm of Banks, Garza-Vargas and Srivastava on Hessenberg matrices, with exact-arithmetic and finite-precision programs and BGS + Dense Schur (end-to-end).
search_aliases:
- QR eigenvalue iteration
- QR algorithm
- Banks Garza-Vargas Srivastava
status: ready
implementation_groups:
- title: Hessenberg input
  implementations: [shifted-qr, rounded-shifted-qr, rounded-shifted-qr-elementary]
- title: General dense input
  implementations: [dense-schur, dense-schur-elementary, dense-eigendecomposition, dense-eigendecomposition-elementary]
theory:
- spectral-theory
- perturbation-theory
- pseudospectral-shattering
result_ids:
- shifted-qr-ritz-dichotomy
- shifted-qr-normal-decoupling
- shifted-qr-rapid-decoupling
uses:
- qr
- hessenberg-reduction
library_results: false
source_guides:
- docs/algorithms/Shifted-QR.md
---

Banks, Garza-Vargas and Srivastava (BGS) choose shifts that drive a subdiagonal entry of a Hessenberg matrix toward zero. A small entry lets the solver split the matrix into two smaller eigenvalue problems.

## Implementations

{{ generated:implementations }}

The [BGS III small-block solver](/explore/algorithms/inverse-iteration/implementations/small-eig/) uses randomized inverse iteration. BGS II can call it on terminal blocks and when choosing shifts. Dense Schur combines these programs with a perturbation and a Hessenberg reduction to handle a general dense input.

## Outline shared by the programs

```text
start from an upper Hessenberg matrix
while an active block remains:
    choose shifts and apply shifted QR steps
    when a subdiagonal coupling is sufficiently small:
        split into smaller diagonal blocks
    solve terminal blocks and collect their eigenvalues
```

{{ statement:shifted-qr-step-cf917bf1 }}

For multiple shifts $s_1,\ldots,s_k$, the shift polynomial is $p(z)=\prod_{j=1}^k(z-s_j)$. The exact-arithmetic program applies a sequence of single-shift steps. The candidate order, the shift search, the storage, and the operation model of each program are specified on its own page.

## Components

{{ generated:components }}

## Results

The results cover decoupling for normal and conditioned nonnormal matrices, and the alternative between accurate Ritz values and early decoupling.

{{ generated:results }}

## Source guide

{{ generated:source-guides }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}
