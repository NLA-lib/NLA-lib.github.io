---
uid: 35f407e5-0625-526a-883f-3dffae35bf7e
kind: algorithm
id: lsqr
title: LSQR
summary: Use bidiagonalization to solve least-squares problems iteratively.
status: outline
order: 9
theory:
- krylov-spaces
- singular-values
families:
- residual-minimization-methods
---

The [zero-start routine](/explore/algorithms/lsqr/implementations/batched/) uses one adjoint product to start and one forward and one adjoint product per step. In exact arithmetic the normal residual is a scalar multiple of the next right Golub–Kahan vector. When it vanishes, the iterate equals $\mathbf{A}^\dagger\mathbf{b}$ even if $\mathbf{A}$ is rank deficient.

## Implementations

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Definition

{{ statement:lsqr-0368af89 }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}

## Family

{{ generated:families }}
