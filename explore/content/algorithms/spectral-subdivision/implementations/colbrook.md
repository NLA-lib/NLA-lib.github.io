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
arithmetic_models:
- id: dense-ops
  title: Dense Ops with supplied scalar arithmetic, multiplication and full QR
implementation_declarations:
- NLAlib.SpectralSubdivision.schurProgram
source_guides:
- docs/algorithms/Logarithmic-Precision-Schur.md
search_aliases:
- Colbrook finite precision Schur
- logarithmic precision Schur decomposition
---

For a general complex matrix $A$ with $\|A\|_2\le1$, choose a tolerance $\delta$ and a failure budget $p$. Colbrook’s theorem gives an upper triangular $T$ and a basis $Q$ satisfying $\|A-QTQ^*\|_2\le\delta$ and $\|Q^*Q-I\|_2\le\delta$ jointly with probability at least $1-p$, under the paper’s arithmetic and sampling assumptions.

**Precision and work.** Write $\Lambda=\log_2(n/(\delta p))$. Colbrook proves that $O(\Lambda)$ mantissa bits per real component and $O(n^3\Lambda^2)$ arithmetic work suffice. NLAlib certifies both errors whenever its checker accepts. Its current native work theorem gives a looser instruction ceiling and counts each dense kernel call once. The native cubic work bound and $1-p$ success guarantee remain open. [Colbrook, Theorem 1](https://arxiv.org/html/2611.29923v1#Thmtheorem1) · [Native accuracy](#theorem-spectral-subdivision-checked-output) · [Native cost](#theorem-spectral-subdivision-instruction-count)

**Example.** At $n=1000$, $\delta=2^{-15}$ and $p=0.01$, **3,301 mantissa bits** suffice in Colbrook’s model for both errors to be at most $2^{-15}$ with probability at least 99%. NLAlib selects 276 levels and 174 Newton steps per cut. For this request its worst-case ceiling is about $5.56\times10^{18}$ unit instructions. [Sufficient precision, Eq. (29)](https://arxiv.org/html/2611.29923v1#S5.E29)

[Algorithm](#section-algorithm) · [Accuracy](#section-accuracy) · [Work and storage](#section-operations-and-storage)

## Algorithm

1. **Split.** Perturb the matrix and choose a random grid. Alternate vertical and horizontal cuts, using the matrix sign to isolate the eigenvalues on one side.
2. **Compress.** Estimate the projector’s rank from its trace. For an interior split, project Gaussian samples and use QR to build a basis.
3. **Assemble.** Apply each change of basis to the full matrix and accumulate it in $Q$. When every diagonal block has order one, the transformed matrix gives $T$.

{{ generated:implementation-source }}

## Accuracy

NLAlib checks reconstruction against the original matrix and orthogonality against the identity. It decodes the stored entries exactly and checks both squared Frobenius norms, which bound the corresponding squared spectral norms.

{{ statement:spectral-subdivision-checked-output }}

## Model of arithmetic

{{ generated:arithmetic-model-selector }}

Each complex entry occupies two scalar cells. The program uses scalar arithmetic, matrix multiplication, full QR and draws from a random tape. The output checker decodes the stored words exactly.

## Operations and Storage

At the start of a level, the diagonal blocks have sizes $m_i$ with $\sum_i m_i=n$. A Newton step on a block of size $m_i$ costs $O(m_i^3)$ with classical kernels. Hence $\sum_i m_i^3\le n^3$ bounds all those steps together. The full-matrix basis updates also cost $O(n^3)$ per level. The depth and the number of Newton steps per cut are each $O(\Lambda)$, giving the paper’s $O(n^3\Lambda^2)$ bound on every run. Its units are rounded real operations and random bits. [Work analysis](https://arxiv.org/html/2611.29923v1#S9.SS3)

The current Lean instruction theorem allows an arbitrary interpreter. A block-size read at offset $j$ must fit in the remaining $n-j$ rows, but the theorem assumes no relation between successive reads. Budgeting the legal sizes $n,n-1,\ldots,1$ independently gives $\sum_{m=1}^n m^3=(n(n+1)/2)^2$. A cubic native proof needs to show that stored block lengths decode exactly and that splitting a block preserves the partition for the reverse scan. [Native scan and split bookkeeping](https://github.com/NLA-lib/NLAlib/blob/880e39b6538872bef8ab6f87acd6347d63cca41b/NLAlib/Eigensolvers/SpectralSubdivision/Alg.lean) · [Current instruction theorem](https://github.com/NLA-lib/NLAlib/blob/880e39b6538872bef8ab6f87acd6347d63cca41b/NLAlib/Eigensolvers/SpectralSubdivision/OperationCount.lean)

{{ statement:spectral-subdivision-instruction-count }}

At $n=1000$, counting the program’s buffers gives at most **28,005,015 scalar cells** including input, output and scratch space, plus the workspace of one matrix kernel. [Level allocations](https://github.com/NLA-lib/NLAlib/blob/880e39b6538872bef8ab6f87acd6347d63cca41b/NLAlib/Eigensolvers/SpectralSubdivision/Alg.lean) · [Split allocations](https://github.com/NLA-lib/NLAlib/blob/880e39b6538872bef8ab6f87acd6347d63cca41b/NLAlib/Eigensolvers/SpectralSubdivision/Split.lean)

## Mathematical method

{{ generated:mathematical-method }}

{{ generated:source-guides }}

[Palomar proof archive](https://palomar-registry.org/entry?id=PALOMAR-2026-11-23-000003&version=1)
