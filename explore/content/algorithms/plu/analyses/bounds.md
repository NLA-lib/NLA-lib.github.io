---
uid: 950c63f7-145d-4d45-b5c5-7f1885b65b50
kind: analysis
id: bounds
algorithm: plu
title: Partial pivoting and element growth
summary: Pivoting can succeed while intermediate entries grow.
status: ready
order: 0
theory:
- subspaces
- matrix-factorization-theory
library_algorithm: partial-pivoting
library_results: false
result_ids:
- partial-pivoting-growth
- partial-pivoting-success
- partial-pivoting-growth-sharp
---

Pivoting can succeed while intermediate entries grow. The sharp example shows how large this growth can be.

The results below retain the mathematical partial-pivoting success and growth guarantees. Each implementation page specifies its own actual pivot policy, original-input domain, arithmetic assumptions, and stored execution bounds.

## Results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
