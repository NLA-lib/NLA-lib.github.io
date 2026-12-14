---
uid: 49a1c190-43f5-5040-b59c-40565e067e96
kind: algorithm
id: preconditioned-conjugate-gradient
title: Preconditioned CG (PCG)
summary: Apply conjugate gradients to a symmetrically preconditioned positive-definite system.
status: outline
order: 1
families:
- galerkin-methods
theory:
- krylov-spaces
- spectral-theory
- finite-precision-krylov
library_algorithm: pcg
search_aliases:
- preconditioned CG
source_guides:
- docs/algorithms/Conjugate-Gradient.md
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
implementation_groups:
- title: Preconditioned CG
  summary: Apply the system matrix and the inverse preconditioner separately.
  implementations:
  - standard
  - batched
  - stored-rounded-zero-start
  execution_labels:
    standard: Vector operators
    batched: Two batched oracles
    stored-rounded-zero-start: Stored from zero
---

For a symmetric positive-definite matrix $\mathbf{A}$ and symmetric positive-definite inverse preconditioner $\mathbf{C}$, PCG corresponds to CG on

$$\mathbf{C}^{1/2}\mathbf{A}\mathbf{C}^{1/2}\mathbf{y}=\mathbf{C}^{1/2}\mathbf{b},\qquad \mathbf{x}=\mathbf{C}^{1/2}\mathbf{y}.$$

The transformed spectrum governs convergence. The preconditioner changes the search spaces; the unpreconditioned CG statements should not be applied verbatim to PCG iterates.

{{ generated:source-guides }}

## Implementations

{{ generated:implementations }}

## Mathematical guarantees

These library results describe the mathematical PCG iterates. The exact recurrence
implementation connects its stored output to those iterates. The separate
[stored scalar program from zero](/explore/algorithms/preconditioned-conjugate-gradient/implementations/stored-rounded-zero-start/)
certifies a rounded run prefix under spectral and precision hypotheses; it does
not inherit the exact convergence rate automatically.

{{ generated:results }}



## Mathematical background

{{ generated:theory }}

## Family

{{ generated:families }}

## Appears under these tasks

{{ generated:task-membership }}
