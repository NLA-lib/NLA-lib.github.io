---
uid: 2e0370c5-dfb6-5566-a7d4-1cd0e423a125
kind: algorithm
id: lanczos-matrix-function
title: Lanczos matrix-function approximation
summary: Run Lanczos, evaluate $f$ on the small tridiagonal matrix, and lift the result to approximate
  $f(A)b$.
status: outline
order: 2
theory:
- matrix-polynomials
- polynomial-approximation
uses:
- lanczos
library_results: false
result_ids:
- lanczos-fa-exactness
- lanczos-fa-formula
- lanczos-fa-interpolation
- lanczos-fa-kernel-near-optimality
- lanczos-fa-near-optimality
- lanczos-fa-near-optimality-lower-bound
- lanczos-fa-uniform-bound
- lanczos-fa-exponential-width
- lanczos-fa-recurrence
- lanczos-fa-cg
---

Run Lanczos, evaluate $f$ on the small tridiagonal matrix, and lift the result to approximate $f(A)b$.

## Implementations

{{ generated:implementations }}

## Definition

{{ statement:nlalib-lanczosfa-bc762b7b }}



## Components

{{ generated:components }}

## Mathematical guarantees

{{ statement:lanczos-fa-uniform-bound }}

### Matrix exponential

For Hermitian positive semidefinite $A$, a nonzero starting vector $b$, and $t\ge 0$,
set $f_t(x)=\exp(-tx)$ and $w=\lambda_{\max}(A)-\lambda_{\min}(A)$. Write
$\delta_d(t)$ for the best error in approximating $f_t(A)b$ by $p(A)b$ over real
polynomials of degree at most $d$.

In exact arithmetic, after $k$ Lanczos steps the error in approximating $f_t(A)b$ is bounded by
$\sqrt{2+2tw}\,\delta_{k-1}(t)$ for $k\ge1$. For $k\ge3$, the alternative bound is
$2t^2w^2\delta_{k-3}(t)$. Both bounds compare errors at the requested time $t$.

## Further results

{{ generated:results }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}
