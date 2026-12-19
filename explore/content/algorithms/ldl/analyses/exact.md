---
uid: 1e0e6a36-9bbd-4398-95dc-08e4fcd66e5c
kind: analysis
id: exact
algorithm: ldl
title: LDL existence and uniqueness
summary: Nonzero Gaussian pivots give a construction for Hermitian inputs.
status: ready
order: 0
theory:
- spectral-theory
- matrix-factorization-theory
---

Nonzero Gaussian pivots give a construction for Hermitian inputs. Invertibility gives uniqueness of the normalized factors.

::: theorem decl:Matrix.IsHermitian.isLDL_luLower name="Construction by elimination"
For a Hermitian matrix with all Gaussian pivots nonzero, the unit lower elimination factor and the pivot vector give an LDL factorization.
:::

::: theorem decl:NLAlib.IsLDL.unique name="Uniqueness"
If the determinant is a unit, any two LDL factorizations in the library convention have the same lower factor and diagonal.
:::

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
