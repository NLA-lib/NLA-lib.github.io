---
uid: 5b47d9ea-c1f0-46f9-98ea-014fafcaece4
kind: analysis
id: residual-certificates
algorithm: gmres
title: GMRES residual certificates and stopping tests
summary: Bound the true residual using either the small projected problem or an additional matrix product with a known error bound.
status: ready
order: 1
theory: [krylov-spaces, finite-precision-krylov]
analysis_dependencies: [gmres/exact]
result_ids:
- gmres-certificate-computed-norm
- gmres-certificate-computed
- gmres-certificate-givens
- gmres-audit-oracle
- gmres-audit-stopping-test
- gmres-measured-residual-test
---

A small projected residual can be misleading when the basis has lost orthogonality or the Arnoldi relation is inexact. The goal is to certify $\|\mathbf b-\mathbf A\widehat{\mathbf x}\|_2\leq t$ for the actual candidate $\widehat{\mathbf x}$ and tolerance $t$. There are two ways to do this.

## Use the projected problem

A certificate starts from the residual of the small Hessenberg problem. It accounts for the normalization error, the basis distortion, the Arnoldi defect applied to the coefficient vector and the error in reconstructing the candidate. If a sequence of Givens rotations supplies the residual estimate, its error also enters the bound.

## Check the candidate with another product

Suppose a fresh product $\mathbf y$ satisfies
$$\|\mathbf A\widehat{\mathbf x}-\mathbf y\|_2\leq\delta\|\widehat{\mathbf x}\|_2.$$
The triangle inequality gives the sufficient stopping test
$$\|\mathbf b-\mathbf y\|_2+\delta\|\widehat{\mathbf x}\|_2\leq t.$$

For the normwise matvec oracle, take $\delta=\varepsilon_{\mathrm{mv}}\|\mathbf A\|_2$. A rounded comparison also needs bounds on the norm evaluations and scalar operations. The measured-residual theorem states those requirements on decoded values.

These are conditional certificates. A program using the second test must account for the extra product and establish the error assumptions for that call. The exact retained-image routine has its own query count.

## Certificate theorems

{{ generated:results }}

## Related analyses

{{ generated:analysis-dependencies }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
