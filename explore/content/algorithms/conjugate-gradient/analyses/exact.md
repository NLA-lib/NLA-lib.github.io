---
uid: 94d30738-9009-4e45-81a3-8be872bfc551
kind: analysis
id: exact
algorithm: conjugate-gradient
title: Exact CG
summary: Why CG minimizes the energy error, how fast it converges and when it terminates.
status: ready
order: 0
theory: [krylov-spaces, polynomial-approximation, chebyshev-polynomials]
---

Each step of CG minimizes the energy error over a growing space of corrections. The initial residual determines that space, so a good starting guess can change both the error and the number of steps needed.

## Energy minimization

Let $\mathbf A$ be symmetric positive definite, $\mathbf A\mathbf x_\star=\mathbf b$ and $\mathbf r_0=\mathbf b-\mathbf A\mathbf x_0$. Write $\mathbf x_k$ for the exact iterate and $\|\mathbf v\|_{\mathbf A}^2=\mathbf v^{\mathsf{T}}\mathbf A\mathbf v$.

{{ statement:cg-optimality }}

The residual is orthogonal to the space of admissible corrections. This condition characterizes the minimizer and leads to the short recurrence.

{{ statement:entry-54393ec6-774c-510b-8e5d-df4f4f7b7a0d }}

{{ statement:entry-5ea3fa86-65cd-584d-affa-921f27e54280 }}

{{ statement:entry-f718cafe-d505-5dc5-b3cb-153ad204ca6d }}

{{ statement:entry-b5d079e2-0c06-547d-bf97-8c505409106b }}

## Convergence and termination

A degree-$k$ polynomial that equals one at zero gives a candidate error. Minimization lets us bound the actual error by choosing any such polynomial. The Chebyshev choice needs only an interval containing the spectrum.

{{ statement:cg-polynomial-bound }}

{{ statement:cg-chebyshev-bound }}

{{ statement:cg-finite-termination }}

For a run capped at $k$ steps, apply these results at $m=\min(k,g)$, where $g$ is the Krylov grade of the initial residual. If $g=0$, the starting guess already solves the system.

## Spectral structure and sharpness

An interval can hide isolated eigenvalues or gaps. The following estimates use more of the spectrum and describe when the bounds can be attained.

{{ statement:entry-102b8c07-bd6f-5c32-91af-9497410a350b }}

{{ statement:entry-ae325865-5edf-5230-babb-d1cb28595cce }}

{{ statement:entry-1a2fb5df-7070-5ba0-a231-3a874f199f98 }}

{{ statement:entry-6ebfe062-a419-5299-b877-bbd1506a7d71 }}

## Other error norms

{{ statement:entry-81978087-c08d-5057-811b-cd7c41d33d7d }}

{{ statement:entry-a4df81d0-303c-59d7-956e-a8f427da92fc }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
