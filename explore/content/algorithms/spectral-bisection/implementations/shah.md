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

For a stored Hermitian matrix $A$ with $\|A\|_2\le R_0$, choose a tolerance $\varepsilon$ and a failure budget $\theta$. Under Shah’s arithmetic and sampling assumptions, with probability at least $1-\theta$ the stored basis $U$ and eigenvalue estimates $d$ satisfy $\|A-U\operatorname{diag}(d)U^*\|_2\le 2\varepsilon R_0$, and every singular value of $U$ lies within $\varepsilon/3$ of one.

**Precision and work.** Write $\Lambda=\log_2(n/(\varepsilon\theta))$. The sufficient mantissa length is $O(\Lambda)$. With classical cubic multiplication and QR, NLAlib’s worst-case work is $O(n^3\log(1/\varepsilon)\,\Lambda)$ for $n\ge2$, using the depth and sign-iteration limits in the precision theorem. The native bound includes scalar instructions and the declared work of the matrix kernels. [Precision theorem](#precision) · [Native work and accuracy theorem](#operation-count-accuracy)

**Example.** At $n=1000$, $R_0=1$, $\varepsilon=2^{-15}$ and $\theta=0.01$, **104 mantissa bits** suffice for reconstruction error at most $2^{-14}$ and singular values within $2^{-15}/3$ of one, jointly with probability at least 99%. The depth is 20 and the sign-iteration cap is 127. At these caps the native work bound is $999{,}199{,}043{,}169{,}780+5{,}565\,T(1000)$, where $T(1000)$ bounds the cost of one matrix kernel at order up to 1,000.

[Algorithm](#section-algorithm) · [Precision in bits](#precision) · [Work and storage](#section-operations-and-storage) · [Combined guarantee for the stored output](#operation-count-accuracy)

## Algorithm

1. **Split.** Choose a random shift. Approximate the matrix sign to separate the part of the spectrum above the shift from the part below it.
2. **Compress.** Estimate the ranks of the two subspaces. Project Gaussian samples and use QR to build bases for the nontrivial split. Continue on the compressed matrices.
3. **Assemble.** Traverse the tree in reverse, combine the child bases and undo the shifts in the eigenvalue estimates.

{{ statement:nlalib-spectralbisection-bisectionprogram-c1b568f6 }}

{{ statement:nlalib-spectralbisection-bisectionroutine-meets }}

## Accuracy

The reference theorem specifies the required mantissa length, exponent range, sampling law and parameter choices for a given $n,\varepsilon,\theta$.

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
