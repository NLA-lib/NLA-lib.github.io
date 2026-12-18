---
uid: 397bb197-87ea-4680-83a3-e176d8d2019b
kind: analysis
id: shah-eigh
algorithm: hermitian-spectral-bisection
title: Accuracy and precision of Shah’s EIGH
summary: Bound the reconstruction error and loss of orthogonality, then determine sufficient working precision for a requested failure probability.
status: ready
order: 0
theory: [spectral-theory, perturbation-theory, random-sampling-models]
---

Shah’s EIGH recursively separates a Hermitian matrix into smaller spectral problems. At each split, the random shift must leave enough room to approximate the matrix sign, and the sampled bases must resolve the two subspaces. The global bound accounts for failures across the whole recursion.

For a supplied radius $R_0\ge\|\mathbf A\|_2$, the target reconstruction error is $2\varepsilon R_0$. The computed basis must also lie within $\varepsilon/3$ of a unitary matrix. The probability that either requirement fails is at most $\theta$ under the hypotheses below.

## Accuracy for a specified machine

The first theorem lets the caller choose the recursion depth and the sign accuracy. It gives separate conditions for the sign iteration, stopping test and deflation.

{{ statement:entry-deb9cd0c-d96b-5430-81a8-91998791c218 }}

## Sufficient precision in bits

Writing unit roundoff as $u=2^{-p}$ turns the roundoff conditions into lower bounds on $p$. The absolute error floor and representable range still matter.

{{ statement:entry-f4d4d0ae-90be-549e-ada9-fcf1cc63b4af }}

## A fixed parameter choice

Fixing the depth and internal tolerances gives a single sufficient bit budget under the following assumptions.

{{ statement:nlalib-floatmachine-isaccurate-measurereal-not-isapproxdiagonalization-eigh-bisectiondepth-le-of-logb-le-of-haslaw-eighsamplelaw }}

## Applications to implementations

The supplied-radius routine takes $R_0$ from its caller. The automatic routine also has to compute a scale and choose internal tolerances. Its own theorem gives a relative reconstruction bound of $\varepsilon\|\mathbf A\|_2$. Each program page states its sampling assumptions, precision requirements and resource bounds.

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
