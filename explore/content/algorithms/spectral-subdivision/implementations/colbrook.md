---
uid: cec4f3b4-d43c-40ad-b55e-f9bbaca6b552
kind: implementation
id: colbrook
algorithm: spectral-subdivision
title: Randomized Schur subdivision in dense Ops
summary: A fixed Ops program for general complex inputs, with alternating spectral cuts, full similarity updates and explicit failure returns.
status: ready
library_algorithm: spectral-subdivision
library_results: false
arithmetic_models:
- id: dense-ops
  title: Dense Ops with supplied scalar arithmetic, multiplication and full QR
implementation_declarations:
- NLAlib.SpectralSubdivision.schurProgram
- NLAlib.SpectralSubdivision.splitBlock
- NLAlib.SpectralSubdivision.subdivideLevel
- NLAlib.SpectralSubdivision.schedule?
source_guides:
- docs/algorithms/Logarithmic-Precision-Schur.md
search_aliases:
- Colbrook finite precision Schur
- logarithmic precision Schur decomposition
---

## Algorithm

The inputs are an $n\times n$ matrix stored by columns in real–imaginary word pairs, the subdivision and Newton iteration caps, and two scale words. Outputs are $Q$, $T$ and a status word. For $n\leq 1$, return $(I,A,0)$ without drawing a sample.

1. Perturb the matrix with scaled complex Gaussian entries, set $Q=I$ and sample the two offsets of the root square.
2. Split each nonscalar diagonal block at its grid cell's midpoint. For a vertical cut, shift the real axis by the midpoint. For a horizontal cut, multiply by $-\mathrm{i}$ before shifting. Starting from this shifted block, iterate $Y\leftarrow(Y+Y^{-1})/2$.
3. Form $P=(I-Y)/2$. Accept a rank $r$ when the real trace lies within one third of an integer in the block's range. If $r$ is interior, take the full QR basis of $P\Omega$ with a fresh Gaussian sketch of $r$ columns. An empty half retains the identity basis.
4. Assemble the local bases into a block-diagonal $B$. Update the **whole** matrix by $S\leftarrow B^*SB$ and the accumulated basis by $Q\leftarrow QB$. Clear the entries below each new diagonal block. Updating the off-diagonal couplings is necessary to reconstruct the original nonnormal matrix.

When every block is scalar, return $(Q,S,0)$. A detected zero pivot, a rejected trace or exhaustion of the depth cap returns $(I,0,1)$. Status zero means that subdivision completed.

{{ generated:implementation-source }}

## Model of arithmetic

{{ generated:arithmetic-model-selector }}

Scalar arithmetic, dimension literals, bounded index queries and individual sample draws are visible in the program. Matrix multiplication and full QR use the supplied dense kernels. Each inverse uses QR followed by checked triangular row solves. The caller selects the scalar format and supplies the uniform and Gaussian streams.

## Operations and Storage

For $n>1$, initialization draws $2n^2$ Gaussian words and two uniform words. An interior split of an order-$m$ block draws another $2mr$ Gaussian words. A completed level uses three full-size matrix products for the two similarity multiplications and basis accumulation. The port stores both output matrices and uses scoped work buffers for the current level and local solves.

For rational tolerance and failure requests in $(0,1/2)$, `schedule?` selects caps and scales using exact rational arithmetic. At $n=2$, tolerance $3/20$ and failure request $1/4$, it gives 96 levels, 69 Newton iterations, perturbation amplitude $2^{-11}$ and grid spacing $2^{-45}$.

## Accuracy

**Registered result.** For $n\geq1$, $\|A\|_2\leq1$ and $0<\delta,p<1/2$, Colbrook's registered program produces exactly upper triangular $T$ on every tape. With probability at least $1-p$, the same output satisfies both $\|A-QTQ^*\|_2\leq\delta$ and $\|Q^*Q-I\|_2\leq\delta$. Its every-tape instruction bound is $O(n^3\log^2(n/(\delta p)))$. Its significand and natural control words use $O(\log(n/(\delta p)))$ bits. [Palomar v1](https://palomar-registry.org/entry?id=PALOMAR-2026-11-23-000003&version=1)

**Native Ops evidence.** Executable regressions exercise both cut directions, coupling updates, sample counts and failure returns. They check triangularity, reconstruction and orthogonality on stored outputs. An end-to-end accuracy, precision and work theorem for this Ops program remains open. The registered program implements sampling from bits and has additional magnitude guards. [Colbrook, Algorithm 1 and sections 7–9](https://arxiv.org/html/2611.29923v1)

Run the native regressions with `lake build --wfail NLAlibTools.SpectralSubdivisionOpsSmoke` in the library checkout. [Native execution tests](https://github.com/NLA-lib/NLAlib/blob/d7717ec73c01baa5dfe7b05ab285fdc807c019ed/NLAlibTools/SpectralSubdivisionOpsSmoke.lean)

{{ generated:source-guides }}

## Mathematical method

{{ generated:mathematical-method }}
