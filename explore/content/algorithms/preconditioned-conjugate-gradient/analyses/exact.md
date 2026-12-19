---
uid: fd4c3159-5a58-43f0-b8ba-10c35e79198e
kind: analysis
id: exact
algorithm: preconditioned-conjugate-gradient
title: Preconditioned CG optimality and convergence
summary: The transformed operator determines the polynomial bound.
status: ready
order: 0
theory:
- krylov-spaces
- spectral-theory
- finite-precision-krylov
library_algorithm: pcg
library_results: false
result_ids:
- pcg-chebyshev-bound
- pcg-finite-termination
- pcg-optimality
- pcg-orthogonality
- pcg-outlier-bound
- pcg-recurrence
- pcg-spectrum-minimax-bound
- pcg-split-system
- preconditioned-lanczos-recurrence
---

The transformed operator determines the polynomial bound. The search space and orthogonality relations depend on the preconditioner.

These library results describe the mathematical PCG iterates. The exact recurrence
implementation connects its stored output to those iterates. The separate
[stored scalar program from zero](/explore/algorithms/preconditioned-conjugate-gradient/implementations/stored-rounded-zero-start/)
certifies a rounded run prefix under spectral and precision hypotheses; it does
not inherit the exact convergence rate automatically.

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
