---
uid: 0b76bfe9-802e-5fb5-afd0-05e41bded896
kind: algorithm
id: block-conjugate-gradient
title: Block CG
summary: Solve several positive-definite systems together using block Krylov spaces.
status: outline
order: 2
families:
- galerkin-methods
theory:
- krylov-spaces
---

Block CG advances a block of right-hand sides together. The [batched routine](/explore/algorithms/block-conjugate-gradient/implementations/batched/) solves a small system with a pseudoinverse at each step. For positive definite $\mathbf{A}$, the updated residual is orthogonal to the preceding search block even if its columns are dependent. This stepwise guarantee leaves convergence at rank loss open.

## Implementations

{{ generated:implementations }}

## Mathematical analyses

{{ generated:analyses }}

## Mathematical background

{{ generated:theory }}

## Family

{{ generated:families }}

## Appears under these tasks

{{ generated:task-membership }}
