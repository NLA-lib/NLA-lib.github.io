---
uid: efe7e08d-ec87-41c6-9be5-0d85c6a62417
kind: analysis
id: exact
algorithm: pluq
title: Reconstruction under row and column permutations
summary: Once both permutations are fixed, ordinary LU theory applies to the reordered matrix.
status: ready
order: 0
theory:
- subspaces
- matrix-factorization-theory
analysis_dependencies:
- lu/exact
library_results: false
---

Once both permutations are fixed, ordinary LU theory applies to the reordered matrix. The routine must also justify the permutations it returns.

::: theorem decl:NLAlib.isLU_luLower_luUpper name="Factorization after permutation"
Apply LU to the permuted square matrix $\mathbf B$ over a field. If every diagonal entry of the constructed upper factor before the last is nonzero, the lower and upper factors give an LU factorization of $\mathbf B$.
:::

This sufficient condition applies to a fixed ordering. The implementation pages establish how the pivot logs determine that ordering.

## Related analyses

{{ generated:analysis-dependencies }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
