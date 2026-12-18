---
uid: 06be042b-7375-5d6a-afa5-fcf963b4332f
kind: algorithm
id: fom
title: Full orthogonalization method (FOM)
summary: Enforce Galerkin orthogonality using a full Krylov basis.
status: outline
theory:
- krylov-spaces
- subspaces
families:
- galerkin-methods
uses:
- arnoldi
---

{{ statement:full-orthogonalization-method-2fbe0187 }}

## Implementations

{{ generated:implementations }}

## Mathematical guarantees

The [zero-start implementation](/explore/algorithms/fom/implementations/basis/) returns the Galerkin iterate for positive definite $\mathbf{A}$, so it agrees with CG. After Arnoldi breakdown, zero columns pad the basis to the requested size.

For a singular projected system, the routine chooses the minimum-norm least-squares coefficients using the pseudoinverse. If the projected equations are inconsistent, the returned residual need not satisfy the orthogonality condition above.

## Components

{{ generated:components }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}

## Family

{{ generated:families }}
