---
uid: 00960587-fb83-450e-b05a-476ea348add3
kind: analysis
id: bounds
algorithm: inverse-iteration
title: Spectral distance in the small eigenproblem
summary: The BGS small-block solver uses inverse iteration to estimate distances to the spectrum.
status: ready
order: 0
theory:
- spectral-theory
- perturbation-theory
- pseudospectral-shattering
---

The BGS small-block solver uses inverse iteration to estimate distances to the spectrum. The following results concern that search under its stated hypotheses.

::: theorem decl:NLAlib.SmallEig.OneEigRun.dist_le_and_norm_le name="Contraction before stopping"
Consider a OneEigRun through step $t$ for a nonempty spectral set in the disk of radius $R$. Assume $|s_0|\le\eta\le\min(0.02R,\beta/5)$, $\beta>0$ and $\tau_i\ge0.9\beta$ throughout. Then $\tau_i\le2.3(0.66)^i R$ and $|s_i|\le10R$ for $i\le t$. The six neighboring probes stay within radius $10R$ under perturbations of size at most $\eta$.
:::

This contraction requires the small-block search hypotheses. General shifted inverse iteration needs a separate analysis.

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
