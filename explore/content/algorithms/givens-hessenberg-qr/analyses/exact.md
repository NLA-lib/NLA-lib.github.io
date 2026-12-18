---
uid: 7b30c963-45ff-4b9d-a4d3-e746abec70ca
kind: analysis
id: exact
algorithm: givens-hessenberg-qr
title: Hessenberg QR by Givens rotations
summary: Adjacent rotations produce a triangular factor.
status: ready
order: 0
theory:
- subspaces
- matrix-factorization-theory
library_results: false
result_ids:
- givens-qr
---

Adjacent rotations produce a triangular factor. Its diagonal determines whether triangular substitution is available.

::: theorem decl:NLAlib.isQR_givensHessenberg name="Thin Hessenberg QR"
If $H$ is upper Hessenberg and $p\le m$, the leading factors form a thin QR factorization: $H=Q_{\mathrm{thin}}R_{\mathrm{thin}}$, $Q_{\mathrm{thin}}^{\mathsf H}Q_{\mathrm{thin}}=I_p$, and $R_{\mathrm{thin}}$ is upper triangular. Full column rank is not required.
:::

::: theorem decl:NLAlib.forall_givensHessenbergR_apply_self_ne_zero_iff name="When triangular solves are nonsingular"
For the same tall upper Hessenberg input, all triangular pivots are nonzero exactly when $H$ has full column rank. A nonsingular back substitution therefore needs this additional rank condition.
:::

::: theorem decl:NLAlib.givensHessenbergR_apply_eq_zero_of_add_two_lt name="Tridiagonal bandwidth"
If $H^{\mathsf H}$ is also upper Hessenberg, as for a rectangular tridiagonal input, then $R_{ij}=0$ for $j>i+2$: the triangularized matrix has only its diagonal and two superdiagonals.
:::

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
