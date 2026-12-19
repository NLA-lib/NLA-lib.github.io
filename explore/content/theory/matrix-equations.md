---
uid: 23b1ff66-824b-58af-8adc-6fd6e82def61
kind: theory
id: matrix-equations
title: Matrix equations and stability
summary: Sylvester, Lyapunov, and Stein equations, spectral-radius criteria, and convergent matrix powers.
status: outline
parents:
- spectral-theory
module_prefixes:
- NLAlib.Matrix.Spectral.HurwitzStability
- NLAlib.Matrix.Spectral.LyapunovBound
- NLAlib.Matrix.Spectral.LyapunovPositivity
- NLAlib.Matrix.Spectral.LyapunovResidual
- NLAlib.Matrix.Spectral.SteinPerturbation
- NLAlib.Matrix.Spectral.SteinPowerDecay
- NLAlib.Matrix.Spectral.PowerBounds
- NLAlib.Matrix.Spectral.SylvesterEquation
- NLAlib.Matrix.Spectral.LyapunovEquation
- NLAlib.Matrix.Spectral.SteinEquation
---

Sylvester and Lyapunov equations describe continuous-time relations between operators; Stein equations provide their discrete-time counterpart. Spectral separation and stability determine solvability and the behavior of matrix-power series. Numerical solution methods require additional algorithmic analysis.

## From residual to error

For a continuous-time Lyapunov equation, bounds on the decay of the matrix exponential control the integral that maps a residual to a solution error. For the discrete-time Stein equation, the analogous series uses powers of the matrix. An explicit power-decay bound can apply even when the first power has spectral norm above one.

[Stein doubling](/explore/algorithms/stein-doubling/) gives an iteration with a residual that can be written in terms of a single matrix power.

## Results

{{ generated:results }}

## Formal definitions

{{ generated:definitions }}

## Used by algorithms

{{ generated:used-by }}

## Broader topics

{{ generated:parent-topics }}
