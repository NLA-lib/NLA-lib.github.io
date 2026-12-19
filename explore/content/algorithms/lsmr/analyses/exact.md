---
uid: 4256bab2-b6de-4825-bf8a-90a37cd1e42a
kind: analysis
id: exact
algorithm: lsmr
title: The LSMR normal residual
summary: The normal residual factors into a scalar and a direction.
status: ready
requires_certificate: NLAlib.Krylov.OracleSolvers.mrState_mem
order: 0
theory:
- krylov-spaces
- singular-values
analysis_dependencies:
- golub-kahan/exact
---

The normal residual factors into a scalar and a direction. Either can vanish at an exact minimum-norm solution.

Let $k$ count completed steps from a zero initial guess. All statements below use exact arithmetic.

::: theorem decl:NLAlib.Krylov.OracleSolvers.mrState_mem name="Krylov membership"
For any real rectangular $\mathbf A$ and right-hand side $\mathbf b$, the exact iterate $\mathbf x_k$ lies in $\mathcal K_k(\mathbf A^{\mathsf{T}}\mathbf A,\mathbf A^{\mathsf{T}}\mathbf b)$.
:::

::: theorem decl:NLAlib.Krylov.OracleSolvers.mrState_normalResidual name="Normal residual"
Write $\mathbf a_k$ for the direction defined by mrAxis. The recurrence gives $$\mathbf A^{\mathsf{T}}(\mathbf b-\mathbf A\mathbf x_k)=f_k\mathbf a_k.$$
:::

::: theorem decl:NLAlib.Krylov.OracleSolvers.mrState_eq_pinv_iff name="Minimum-norm solution"
The identity $\mathbf x_k=\mathbf A^\dagger\mathbf b$ holds if and only if $f_k=0$ or $\mathbf a_k=\mathbf 0$. No full-rank assumption is required.
:::

## Related analyses

{{ generated:analysis-dependencies }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
