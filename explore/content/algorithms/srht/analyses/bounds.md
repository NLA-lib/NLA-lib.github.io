---
uid: 611f979f-37b7-4aee-9035-80f35aa16265
kind: analysis
id: bounds
algorithm: srht
title: Hadamard sketch embeddings
summary: Random signs flatten the input before subsampling.
status: ready
order: 0
theory:
- random-matrices
- concentration
- sketching-theory
library_results: false
result_ids:
- srht-flattening
- srht-ose
- srht-osi
- srht-pcp
- jl-srht
- amm-srht-spectral
---

Random signs flatten the input before subsampling. Embedding, multiplication and projection-cost estimates require different dimension conditions.

{{ statement:srht-flattening }}

## Further results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
