---
uid: cddeee61-2763-4248-a4e6-f649b9074a8c
kind: algorithm
id: lsmr
title: LSMR
summary: Reduce the normal residual using Golub–Kahan bidiagonalization.
status: outline
order: 10
theory:
- krylov-spaces
- singular-values
families:
- residual-minimization-methods
---

LSMR targets $\|\mathbf{A}^{\mathsf{T}}(\mathbf{b}-\mathbf{A}\mathbf{x})\|_2$ using products with $\mathbf{A}$ and $\mathbf{A}^{\mathsf{T}}$. A second rotation sequence updates the directions without forming $\mathbf{A}^{\mathsf{T}}\mathbf{A}$.

The [zero-start routine](/explore/algorithms/lsmr/implementations/batched/) shares its first search direction with [LSQR](/explore/algorithms/lsqr/). The second rotation gives an exact formula for the normal residual and a criterion for reaching the minimum-norm solution, including at breakdown.

## Implementations

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}

## Family

{{ generated:families }}
