---
uid: a981e723-0960-4dcb-9058-6821eed30e67
kind: analysis
id: exact
algorithm: block-conjugate-gradient
title: Block CG search spaces and orthogonality
summary: A pseudoinverse allows the search block to lose rank.
status: ready
requires_certificate: NLAlib.Krylov.OracleSolvers.blockState_residual
order: 0
theory:
- krylov-spaces
---

A pseudoinverse allows the search block to lose rank. The orthogonality result concerns consecutive steps.

Let $k$ count completed steps from a zero initial guess. All statements below use exact arithmetic.

::: theorem decl:NLAlib.Krylov.OracleSolvers.blockState_residual name="Residual identity"
For any real square $\mathbf A$ and block $\mathbf B$, the exact recurrence satisfies $\mathbf R_k=\mathbf B-\mathbf A\mathbf X_k$.
:::

::: theorem decl:NLAlib.Krylov.OracleSolvers.blockState_mem name="Krylov membership"
The columns of $\mathbf X_k$ lie in $\mathcal K_k(\mathbf A,\mathbf B)$ and those of $\mathbf P_k$ lie in $\mathcal K_{k+1}(\mathbf A,\mathbf B)$.
:::

::: theorem decl:NLAlib.Krylov.OracleSolvers.blockState_orthogonal name="One-step orthogonality"
If $\mathbf A$ is positive definite, $\mathbf P_k^{\mathsf{T}}\mathbf R_{k+1}=\mathbf 0$ even for dependent search columns.
:::

::: theorem decl:NLAlib.Krylov.OracleSolvers.blockState_correction name="Galerkin correction"
For positive definite $\mathbf A$, the increment $\mathbf X_{k+1}-\mathbf X_k$ is the Galerkin inverse on the current search block applied to $\mathbf R_k$.
:::

These identities alone give no convergence rate after a loss of block rank.

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
