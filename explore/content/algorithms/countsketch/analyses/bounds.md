---
uid: 6f22b545-2fd7-46fa-9115-cc38d3383913
kind: analysis
id: bounds
algorithm: countsketch
title: CountSketch moments and embeddings
summary: Collision probabilities govern the second moment.
status: ready
order: 0
theory:
- random-matrices
- concentration
- sketching-theory
library_results: false
result_ids:
- countsketch-second-moment
- countsketch-jl-moment
- countsketch-osi
- amm-countsketch
---

Collision probabilities govern the second moment. The embedding and matrix multiplication bounds specify how the sketch dimension enters.

{{ statement:countsketch-second-moment }}

## Further results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
