---
uid: 6dca0a4c-9ca3-4fc1-965b-c12ef861e378
kind: analysis
id: perturbed
algorithm: lanczos-matrix-function
title: Matrix functions from a perturbed Lanczos run
summary: How errors in the basis, tridiagonal matrix and initial normalization affect the approximation.
status: ready
order: 1
theory: [finite-precision-krylov, polynomial-approximation]
analysis_dependencies: [lanczos/perturbed, lanczos-matrix-function/exact]
---

Use the computed basis and tridiagonal matrix from a positive-length three-term run. These estimates evaluate the small matrix function and the final multiplication exactly. Errors in those additional operations would require separate bounds.

## Approximation on the enlarged interval

A backward perturbation can move eigenvalues outside the original spectral interval. The approximation hypotheses therefore cover the enlarged interval as well.

{{ statement:entry-5145e687-da93-5a11-985f-7ea8b8fbd3fa }}

{{ statement:entry-b4012e69-339b-5cb9-9b26-fa8e915d61e2 }}

## Returning to the original input

The computed first vector can differ from the normalized input. Restoring the input scale introduces another error term.

{{ statement:entry-b0ce97a6-15df-56de-9524-49165314ede3 }}

{{ statement:entry-afe0f1eb-e662-51a9-9535-5bacc015731b }}


## Related analyses

{{ generated:analysis-dependencies }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
