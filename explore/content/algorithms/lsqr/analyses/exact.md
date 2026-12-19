---
uid: 0b96b210-9d4c-4db8-a0ef-5ab86f0ed270
kind: analysis
id: exact
algorithm: lsqr
title: The LSQR normal residual
summary: The next right bidiagonalization vector and two scalars determine whether the iterate has reached the minimum-norm solution.
status: ready
requires_certificate: NLAlib.Krylov.OracleSolvers.qrState_mem
order: 0
theory:
- krylov-spaces
- singular-values
analysis_dependencies:
- golub-kahan/exact
---

The next right bidiagonalization vector and two scalars determine whether the iterate has reached the minimum-norm solution.

Let $k$ count completed steps from a zero initial guess. All statements below use exact arithmetic.

::: theorem decl:NLAlib.Krylov.OracleSolvers.qrState_mem name="Krylov membership"
For any real rectangular $\mathbf A$ and right-hand side $\mathbf b$, the exact iterate $\mathbf x_k$ lies in $\mathcal K_k(\mathbf A^{\mathsf{T}}\mathbf A,\mathbf A^{\mathsf{T}}\mathbf b)$.
:::

::: theorem decl:NLAlib.Krylov.OracleSolvers.qrState_normalResidual name="Normal residual"
Write $\mathbf v_{k+1}$ for the next right Golub–Kahan vector. The recurrence gives $$\mathbf A^{\mathsf{T}}(\mathbf b-\mathbf A\mathbf x_k)=u_k f_k\mathbf v_{k+1}.$$
:::

::: theorem decl:NLAlib.Krylov.OracleSolvers.qrState_eq_pinv_iff name="Minimum-norm solution"
The identity $\mathbf x_k=\mathbf A^\dagger\mathbf b$ holds if and only if $u_k=0$, $f_k=0$ or $\mathbf v_{k+1}=\mathbf 0$. No full-rank assumption is required.
:::

## Related analyses

{{ generated:analysis-dependencies }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
