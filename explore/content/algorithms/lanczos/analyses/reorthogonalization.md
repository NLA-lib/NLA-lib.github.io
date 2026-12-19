---
uid: db4155bf-8699-4c92-8602-5cb0e9f24caf
kind: analysis
id: reorthogonalization
algorithm: lanczos
title: Full reorthogonalization
summary: Why two projection sweeps preserve the exact recurrence and which rounded steps retain orthogonality.
status: ready
order: 2
theory: [finite-precision-krylov, krylov-spaces]
analysis_dependencies: [lanczos/exact]
---

After subtracting the two terms of the ordinary recurrence, project the residual twice against the entire stored basis. The raw norm before those sweeps and the norm afterwards play different roles in the analysis.

## Exact arithmetic

For a Hermitian operator the residual is already orthogonal to the basis. The extra projections vanish.

{{ statement:entry-c5a8c939-5002-53fb-9619-f78a7342d70f }}

## Admissible prefix in rounded arithmetic

Let $\nu_j$ be the computed raw norm and $\beta_j$ the computed norm after both sweeps. For $\tau>0$, retain consecutive steps satisfying $\beta_j>\tau\nu_j$, stopping at the first failure. A small surviving component can magnify projection errors during normalization. The [reorthogonalized run model](/explore/library/declarations/NLAlib.LanczosReorthRun/) accounts for this effect explicitly.

Here $k$ is the length of a nonempty admissible prefix. Write $\varepsilon$ for the basic operation allowance and $\varepsilon_1,\varepsilon_2,\varepsilon_3$ for the basis-extension error parameters. The orthogonality and recurrence levels are

$$\mu=2(\varepsilon_1+\varepsilon_3/\tau+\varepsilon),\qquad
\delta=\mu+\varepsilon+\varepsilon_2.$$

The threshold $\eta_0$ bounds the incoming basis defect required by the projection estimates. The fixed-point condition below keeps that assumption valid as the basis grows.

{{ statement:entry-6f0239db-692b-5c68-bd8b-fd58f0bf9839 }}

{{ statement:entry-01a2a133-dda7-506f-8b1e-23a886081919 }}

## Backward error and spectral consequences

The backward model uses a symmetric perturbation in the original dimension. With $\mathbf{H}$ the input operator, its radius is $e=100(k+1)\delta\|\mathbf{H}\|_2$. This yields interlacing and eigenvalue counts on the admissible prefix.

{{ statement:entry-e0118898-bd0e-5173-b422-a7f43632025f }}

{{ statement:entry-c76c0b2b-6b40-5e1c-a88d-8bfa4efcc042 }}

{{ statement:entry-d26453a3-df54-5377-8832-1975906f9e91 }}

{{ statement:entry-051dc68b-f768-524f-8a7b-7ca18e061a4c }}

## Quadrature on the prefix

{{ statement:entry-11c4284e-b2ea-516d-aa9a-47f07f62d9a6 }}

## Related analysis

{{ generated:analysis-dependencies }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
