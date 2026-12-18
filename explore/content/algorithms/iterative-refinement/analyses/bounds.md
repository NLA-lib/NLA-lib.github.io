---
uid: a8012187-4a08-4497-a326-a949b42a633b
kind: analysis
id: bounds
algorithm: iterative-refinement
title: Iterative refinement under local errors
summary: Bounds on residual evaluation, correction and update control the next forward error.
status: ready
order: 0
theory:
- finite-precision
- perturbation-theory
- matrix-factorization-theory
library_algorithm: iterative-refinement
library_results: false
result_ids:
- iterative-refinement-forward-error
---

Bounds on residual evaluation, correction and update control the next forward error. Different precisions can enter these terms separately.

## A run with bounded local errors

The library analyses a run through four accuracy parameters, one for each source of error. They are not unit roundoffs, so the same theorem applies to any way of computing the three operations.

{{ statement:nlalib-refinementrun-c07e970e }}

The residual has two parameters because it has two errors: $\eta$ is the error of computing it, relative to the size of its operands, and $\zeta$ is the error of rounding the result to the working precision, relative to the residual itself.

{{ statement:iterative-refinement-forward-error }}

{{ statement:nlalib-refinementrun-norm-sub-x-succ-le }}

The solve accuracy comes from the backward error of the solver:

{{ statement:nlalib-norm-inv-mulvec-sub-le-of-add-mulvec-eq }}

## What the bound says for three precisions

With parameters of the orders $\theta\sim\kappa u_f$, $\eta\sim u_r$ and $\zeta,\varepsilon\sim u$, then, dropping constants and dimension factors:

| Setting | $(u_f,u,u_r)$ | Convergence needs | Limiting relative error |
| --- | --- | --- | --- |
| Fixed precision | $(u,u,u)$ | $\kappa u\ll1$ | $\kappa u$ |
| Traditional, extended residual | $(u,u,u^2)$ | $\kappa u\ll1$ | $u$ |
| Low-precision factorization | $(u_f,u,u)$ | $\kappa u_f\ll1$ | $\kappa u$ |
| Three precisions | $(u_f,u,u^2)$ | $\kappa u_f\ll1$ | $u$ |

The table drops constants and dimension factors, so it is a reading of the theorem and not a library statement. The [certified three-precision program](/explore/algorithms/iterative-refinement/implementations/three-precision/) proves the parameters with their factors: $\theta=48(n+1)^2\kappa u_f$, $\eta=(1+u)(n+1)\gamma_{n+1}(u_r)$ and $\zeta=\varepsilon=u$.

The factorization precision sets the rate. It enters the limiting term only through $1+\theta$ and $1-\varphi$, so for $\varphi$ bounded away from one a less accurate solve changes that term by a constant factor.

### Relation to Carson and Higham

Carson and Higham (*Accelerating the solution of linear systems by iterative refinement in three precisions*, SIAM J. Sci. Comput. 40, 2018, Theorem 3.2 and Corollary 3.3) work in the $\infty$-norm with componentwise residual bounds and reach the limiting accuracy $4pu_r\operatorname{cond}(\mathbf{A},\mathbf{x})+u$, with $p$ the largest number of nonzeros in a row of $[\mathbf{A}\ \mathbf{b}]$. The theorem above differs in three ways:

- It is normwise in the 2-norm, so $\kappa_2(\mathbf{A})$ replaces $\operatorname{cond}(\mathbf{A},\mathbf{x})$. This is weaker for badly scaled systems.
- Its rate $\varphi$ contains $\kappa(\zeta+\eta)$. Their rate depends only on the solve, through a quantity $\mu_i$ that this analysis does not track.
- Their normwise and componentwise backward-error results are not covered.

## Results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
