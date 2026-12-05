---
uid: cec4f3b4-d43c-40ad-b55e-f9bbaca6b552
kind: implementation
id: colbrook
algorithm: spectral-subdivision
title: Colbrook’s randomized complex Schur solver
summary: A dense Ops program for general complex matrices, with an instruction bound and a certified check of the stored Schur factors.
status: ready
library_algorithm: spectral-subdivision
library_results: false
result_ids:
- spectral-subdivision-checked-output
- spectral-subdivision-instruction-count
- spectral-subdivision-grid-separation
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

Given a general complex square matrix $A$, NLAlib seeks an upper triangular $T$ and a nearly unitary $Q$ with $A\approx QTQ^*$. Every output returned by `checkedRun` meets the requested absolute tolerance $\delta$ for both reconstruction and orthogonality. Colbrook’s published analysis also gives a precision sufficient for success with probability at least $1-p$ in his arithmetic model. Proving that probability for NLAlib’s dense Ops solver remains open.

[Algorithm](#section-algorithm) · [Precision in bits](#section-accuracy-and-precision) · [Work and storage](#section-operations-and-storage) · [Measured native run](#section-checked-output-on-one-run)

## Algorithm

The inputs are an $n\times n$ matrix stored by columns in real–imaginary word pairs, the subdivision and Newton iteration caps, and two scale words. Outputs are $Q$, $T$ and a status word. For $n\leq 1$, return $(I,A,0)$ without drawing a sample.

1. Perturb the matrix with scaled complex Gaussian entries, set $Q=I$ and sample the two offsets of the root square.
2. Split each nonscalar diagonal block at its grid cell's midpoint. For a vertical cut, shift the real axis by the midpoint. For a horizontal cut, multiply by $-\mathrm{i}$ before shifting. Starting from this shifted block, iterate $Y\leftarrow(Y+Y^{-1})/2$.
3. Form $P=(I-Y)/2$. Accept a rank $r$ when the real trace lies within one third of an integer in the block's range. If $r$ is interior, take the full QR basis of $P\Omega$ with a fresh Gaussian sketch of $r$ columns. An empty half retains the identity basis.
4. Assemble the local bases into a block-diagonal $B$. Update the **whole** matrix by $S\leftarrow B^*SB$ and the accumulated basis by $Q\leftarrow QB$. Clear the entries below each new diagonal block. Updating the off-diagonal couplings is necessary to reconstruct the original nonnormal matrix.

When every block is scalar, return $(Q,S,0)$. A detected zero pivot, a rejected trace or exhaustion of the depth cap returns $(I,0,1)$. Status zero means that subdivision completed.

{{ generated:implementation-source }}

## Accuracy and precision

**How many bits suffice?** At the same settings used on Shah’s page, $n=1000$, $\delta=2^{-15}$ and $p=0.01$, Colbrook’s direct precision formula gives **3,301 mantissa bits per real component** for a general complex matrix with $\|A\|_2\le1$. The joint error target is $2^{-15}\approx3.052\times10^{-5}$, with success probability at least 99% in the paper’s model. Shah’s 104-bit example concerns Hermitian diagonalization and its own error criterion. [Colbrook, Theorem 1 and Eq. (29)](https://arxiv.org/html/2611.29923v1#S5.E29) · [Shah’s precision example](/explore/algorithms/spectral-bisection/implementations/shah/#precision)

| Matrix order $n$ | Requested $\delta$ | Requested $p$ | Sufficient bits in Colbrook’s model | Native depth cap $L$ | Native Newton steps per cut $c$ |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | $3/20$ | $1/4$ | 1,214 | 96 | 69 |
| 64 | $2^{-8}$ | $2^{-8}$ | 2,413 | 194 | 130 |
| 1,000 | $2^{-15}$ | $1/100$ | 3,301 | 276 | 174 |

The bit column evaluates Eq. (29) with $C_0=2^{20}$, the paper’s dyadic requests, and no optional guard bits. For the last row the internal failure request is $1/128$. The Newton stability condition in Table 1 determines the maximum. The kernel budget gives 3,301 bits, the sampler gives 478, and the largest representation requirement is 441. The deciding term is $\lceil\log_2(2^{20}n^6\,2^{31}(c+1)K^8B^{16})\rceil$, with $K=9000\cdot2^{54}$ and $B=162\cdot8{,}192{,}000\cdot2^{135}$. These are sufficient precisions.

NLAlib’s `schedule?` supplies the two caps and scale words; at $n=1000$ the perturbation amplitude is $2^{-32}$ and the grid spacing is $2^{-135}$. The native caller chooses the arithmetic precision. [Precision conditions and parameter choices](https://arxiv.org/html/2611.29923v1#S5.SS3) · [Native schedule selector](https://github.com/NLA-lib/NLAlib/blob/880e39b6538872bef8ab6f87acd6347d63cca41b/NLAlib/Eigensolvers/SpectralSubdivision/Schedule.lean)

## Model of arithmetic

{{ generated:arithmetic-model-selector }}

NLAlib stores each complex entry as two scalar words. The program calls the supplied matrix multiplication and full QR kernels, implements the triangular solves with scalar operations, and consumes Gaussian and uniform words from the supplied tape. The published precision bound assumes round-to-nearest arithmetic with $u=2^{-b}$, sufficient exponent range, the specified kernel error bounds and independent random bits for sampling. The native output check decodes finite words exactly to rationals. [Arithmetic and conditioning](https://arxiv.org/html/2611.29923v1#S2)

## Operations and Storage

| Matrix order and schedule above | Native instruction cap | Cells in the five supplied buffers | Initial sample words |
| ---: | ---: | ---: | ---: |
| 2 | 100,868,357 | 27 | 10 |
| 64 | 54,193,144,295,823 | 24,579 | 8,194 |
| 1,000 | 5,561,992,301,096,265,267 | 6,000,003 | 2,000,002 |

{{ statement:spectral-subdivision-instruction-count }}

The five buffers hold three complex $n\times n$ matrices ($A,Q,T$), two scale words and one status word. Their capacity is $6n^2+3$ cells. At $n=1000$ that is 48,000,024 bytes (45.8 MiB) if each cell occupies eight bytes. A completed level uses three full-size products. Each interior split of rank $r$ in a block of order $m$ draws $2mr$ further Gaussian words. [Native storage theorem](https://github.com/NLA-lib/NLAlib/blob/880e39b6538872bef8ab6f87acd6347d63cca41b/NLAlib/Eigensolvers/SpectralSubdivision/Problem.lean)

**Peak storage from the program’s allocations.** For $n\ge2$, the largest allocation path is a Newton inverse on a block of order $m\le n$. The subdivision and level buffers occupy $6n^2+3n+4$ scratch cells. The local basis, projector, inverse and solve buffers add $16m^2+2m+8$. The sketch and the inverse run in separate scopes, and each level releases its buffers before the next. Counting these allocations gives at most $22n^2+5n+12$ scratch cells, or $28n^2+5n+15$ total including the five supplied buffers, before kernel workspace. At $n=1000$ those counts are **22,005,012 scratch** and **28,005,015 total**. Add the largest workspace used by one multiplication or QR call. This bound follows from inspecting the allocation sizes. [Level buffers](https://github.com/NLA-lib/NLAlib/blob/880e39b6538872bef8ab6f87acd6347d63cca41b/NLAlib/Eigensolvers/SpectralSubdivision/Alg.lean) · [Split and inverse buffers](https://github.com/NLA-lib/NLAlib/blob/880e39b6538872bef8ab6f87acd6347d63cca41b/NLAlib/Eigensolvers/SpectralSubdivision/Split.lean)

**Arithmetic work in the paper.** Colbrook counts the real arithmetic inside classical matrix kernels and the bits used by the sampler. The orders $m$ of disjoint blocks at a level sum to $n$, so $\sum m^3\le n^3$. This yields $O(n^3\log^2(n/(\delta p)))$ work on every execution. The paper reports median counts of $1.58\times10^9$ real primitives for generic matrices and $1.18\times10^9$ for defective matrices at $n=64$, $\delta=p=2^{-8}$. [Work analysis](https://arxiv.org/html/2611.29923v1#S9.SS3) · [Measured work, Figure 1](https://arxiv.org/html/2611.29923v1#S10)

## Checked output on one run

{{ statement:spectral-subdivision-checked-output }}

For the first row of the tables, the native binary64 diagnostic backend ran on the nonnormal matrix

$$A=\begin{pmatrix}-1/2&0\\1/4+\mathrm{i}/8&1/2\end{pmatrix}.$$

With the regression’s fixed tape, the first cut separated both eigenvalues. The two reported errors below are Frobenius norms computed from exact rational squared norms of the stored words, rounded here for display. Each bounds the corresponding spectral-norm error.

| Quantity | Native run |
| --- | ---: |
| Reconstruction $\|A-QTQ^*\|_F$ | $4.272\times10^{-4}$ |
| Orthogonality $\|Q^*Q-I\|_F$ | $1.207\times10^{-15}$ |
| Exactly upper triangular | Yes |
| Unit instructions, including bookkeeping | 159,213 |
| Dense products / QR calls | 73 / 70 |
| Tape words consumed | 14 |
| Peak scratch / total resident cells | 110 / 137 |

Both errors meet the requested $3/20$. The instruction and storage measurements use one unit per dense kernel call and zero declared internal kernel workspace. With separately priced kernels the same trace costs 159,070 other instructions plus 72 square products, one matrix–vector product, 69 square QR calls and one QR on a single column. All square kernels here have order two. These counts cover subdivision through its return. The independent rational check runs afterward. This is one fixed-tape observation at binary64’s 53-bit significand precision. [Native regression and diagnostic kernels](https://github.com/NLA-lib/NLAlib/blob/880e39b6538872bef8ab6f87acd6347d63cca41b/NLAlibTools/SpectralSubdivisionOpsSmoke.lean)

## Grid and rank guarantees

{{ statement:spectral-subdivision-grid-separation }}

For the $n=1000$ schedule, the paper’s margin is $r=1/8{,}192{,}000$ in units of grid spacing. With exact uniform offsets ($e=0$), the native grid theorem bounds the probability of a close line by $1/2048$, about 0.049%. This covers the grid event for a fixed spectrum. The rank theorem separately bounds the real-trace error by $m\|P-\widehat P\|_2$ plus rounded summation error for a block of order $m$, including oblique projectors. [Rank-recovery proof](https://github.com/NLA-lib/NLAlib/blob/880e39b6538872bef8ab6f87acd6347d63cca41b/NLAlib/Eigensolvers/SpectralSubdivision/Rank.lean)

## References

[Colbrook’s paper](https://arxiv.org/html/2611.29923v1) · [Palomar proof archive](https://palomar-registry.org/entry?id=PALOMAR-2026-11-23-000003&version=1)

{{ generated:source-guides }}

## Mathematical method

{{ generated:mathematical-method }}
