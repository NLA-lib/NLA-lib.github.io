---
uid: c4c95246-b768-591e-9acc-0d7479c59c31
kind: implementation
id: shah
algorithm: spectral-bisection
title: Shah’s randomized Hermitian eigensolver
summary: Shah's Hermitian eigensolver with an explicit precision bound, stored-word arithmetic, and certified resources.
status: ready
library_algorithm: spectral-bisection
library_results: false
arithmetic_models:
- id: float-machine
  title: Floating-point machine, Shah's contract
search_aliases:
- Randomized, finite precision
- Shah bisection
- Randomized spectral bisection
result_ids:
- spectral-bisection-diagonalization
- spectral-bisection-diagonalization-bits
order: 0
source_guides:
- docs/algorithms/Spectral-Bisection.md
---

Given a stored Hermitian matrix $\mathbf{A}$ with $\|\mathbf{A}\|_2\le R_0$, Shah’s program uses a tolerance $\varepsilon$ and failure budget $\theta$ to compute a basis $\mathbf{U}$ and real eigenvalue estimates $\mathbf{d}$. Under the [precision and sampling assumptions](#precision), the reconstruction error is at most $2\varepsilon R_0$ and the singular values of $\mathbf{U}$ lie between $1-\varepsilon/3$ and $1+\varepsilon/3$, with probability at least $1-\theta$.

[Algorithm](#section-algorithm) · [Precision in bits](#precision) · [Work and storage](#section-operations-and-storage) · [Combined guarantee for the stored output](#operation-count-accuracy)

## Algorithm

1. **Split.** Choose a random shift. Approximate the matrix sign to separate the part of the spectrum above the shift from the part below it.
2. **Compress.** Estimate the ranks of the two subspaces. Project Gaussian samples and use QR to build bases for the nontrivial split. Continue on the compressed matrices.
3. **Assemble.** Traverse the tree in reverse, combine the child bases and undo the shifts in the eigenvalue estimates.

{{ statement:nlalib-spectralbisection-bisectionprogram-c1b568f6 }}

{{ statement:nlalib-spectralbisection-bisectionroutine-meets }}

## Accuracy

**How many bits suffice?** For dimension $n=1000$, tolerance $\varepsilon=2^{-15}$ and failure probability $\theta=0.01$, the reference theorem gives a sufficient precision of 104 bits. The theorem specifies the primitive accuracy, exponent range, sampling law and recursion limits needed for this conclusion.

{{ statement:nlalib-floatmachine-isaccurate-measurereal-not-isapproxdiagonalization-eigh-bisectiondepth-le-of-logb-le-of-haslaw-eighsamplelaw }}

The stored-output theorem transfers the reference guarantee to decoded words when the arithmetic and random tape realize the reference assumptions.

{{ statement:nlalib-spectralbisection-measurereal-not-accepts-le-of-wordspecification }}

## Model of arithmetic

{{ generated:arithmetic-model-selector }}

The dense word model supplies scalar arithmetic and decoding, matrix multiplication, full QR, comparisons, bounded integer conversions, and explicit random draws. Scalar transformations, copies, control flow, and allocation are counted separately. This is a parameterized arithmetic model; a concrete floating-point format must establish the primitive accuracy and range assumptions.

Matrix multiplication and QR have supplied work and workspace costs. The bounds below count abstract scalar cells, rather than bytes. Complex matrix entries occupy two cells.

## Operations and Storage

Write $T(k)$ for a monotone, superadditive bound on a matrix primitive whose largest dimension is $k$. Require this bound for every primitive shape, including zero dimensions. Let $\mathcal{H}(n,L,c)$ denote the static program budget with matrix-kernel work set to zero: it includes scalar arithmetic, sampling, literals, queries, addressing, control flow, frames, and allocation.

{{ statement:nlalib-spectralbisection-certifies-work }}

This work bound uses the supplied primitive costs. Counting bit operations additionally requires bit costs for scalar arithmetic, matrix multiplication, QR, and sampling; the precision requirement below specifies how accurately those primitives must operate.

Let $E(n)$ be the maximum workspace cost of multiplication and QR over all call dimensions at most $n$; no monotonicity of workspace is required.

{{ statement:nlalib-spectralbisection-staticpeak-workspaceenvelope-le }}

{{ statement:nlalib-spectralbisection-initialbytes-add-staticpeak-workspaceenvelope-le }}

The combined theorem gives the scalar instruction count explicitly and bounds the numerical error of the same run.

{{ statement:spectral-bisection-operation-count-accuracy }}

## Further numerical results

The general reference bounds below allow dimension-dependent primitive errors. The [precision theorem above](#precision) specializes these bounds to explicit primitive constants.

{{ generated:results }}

## Mathematical method

{{ generated:mathematical-method }}

{{ generated:source-guides }}
