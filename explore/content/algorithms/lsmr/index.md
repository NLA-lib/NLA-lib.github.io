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

LSMR targets $\|\mathbf{A}^\top(\mathbf{b}-\mathbf{A}\mathbf{x})\|_2$ using products with $\mathbf{A}$ and $\mathbf{A}^\top$. A second rotation sequence updates the directions without forming $\mathbf{A}^\top\mathbf{A}$.

## Implementations

{{ generated:implementations }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}

## Family

{{ generated:families }}
