---
uid: 9551a39e-a8c2-4441-8a8e-8cc55a701528
kind: analysis
id: exact
algorithm: golub-kahan
title: Block Golub–Kahan relations
summary: The two coupled matrix identities determine the band structure and the Krylov ranges of the block factors.
status: ready
order: 0
theory:
- krylov-spaces
- subspaces
- singular-values
- perturbation-theory
- finite-precision-krylov
library_algorithm: block-golub-kahan
library_results: false
result_ids:
- block-golub-kahan-existence
- block-golub-kahan-krylov-range
- block-golub-kahan-band-structure
- block-golub-kahan-factored-output
---

The two coupled matrix identities determine the band structure and the Krylov ranges of the block factors.

These statements hold in exact arithmetic, for every $\mathbf{A}$, every start block, and every exact extension scheme. Dependent start columns, rank-deficient $\mathbf{A}$, and breakdown inside the run are included: a dropped direction is a zero column of the stored basis.

{{ statement:nlalib-isblockgolubkahan-mul-blockprefix-right-eq }}

{{ statement:nlalib-isblockgolubkahan-conjtranspose-mul-left-eq }}

{{ statement:nlalib-isblockgolubkahan-gramdefect-right-eq-zero }}

{{ statement:nlalib-isblockgolubkahan-range-blockprefix-right }}

{{ statement:block-golub-kahan-band-structure }}

{{ statement:block-golub-kahan-existence }}

{{ statement:block-golub-kahan-factored-output }}

## Further results

{{ generated:results }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
