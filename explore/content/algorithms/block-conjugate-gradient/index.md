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

Block CG advances a block of right-hand sides together. The batched implementation uses small Gram matrices and pseudoinverses. Lean verifies its costs. Convergence at rank loss remains open.

## Implementations

{{ generated:implementations }}

## Mathematical background

{{ generated:theory }}

## Family

{{ generated:families }}

## Appears under these tasks

{{ generated:task-membership }}
