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

Given a complex square matrix $A$, Colbrook’s algorithm computes a nearly unitary basis $Q$ and an upper triangular matrix $T$ such that $A\approx QTQ^*$. The tolerance $\delta$ controls both the reconstruction error and the loss of orthogonality.

[Algorithm](#section-algorithm) · [Accuracy](#section-accuracy) · [Work and storage](#section-operations-and-storage)

## Algorithm

1. **Split.** Perturb the matrix and choose a random grid. Alternate vertical and horizontal cuts, using the matrix sign to isolate the eigenvalues on one side.
2. **Compress.** Estimate the projector’s rank from its trace. For an interior split, project Gaussian samples and use QR to build a basis.
3. **Assemble.** Apply each change of basis to the full matrix and accumulate it in $Q$. When every diagonal block has order one, the transformed matrix gives $T$.

{{ generated:implementation-source }}

## Accuracy

**How many bits suffice?** For $n=1000$, $\|A\|_2\le 1$, tolerance $\delta=2^{-15}$ and failure probability $p=0.01$, Colbrook’s theorem gives **3,301 mantissa bits** per real component. Under its arithmetic and sampling assumptions, both errors are at most $2^{-15}$ with probability at least 99%. [Colbrook, Theorem 1 and Eq. (29)](https://arxiv.org/html/2611.29923v1#S5.E29)

NLAlib certifies both errors whenever its output checker accepts. Proving the 99% success probability for the native program remains open.

{{ statement:spectral-subdivision-checked-output }}

## Model of arithmetic

{{ generated:arithmetic-model-selector }}

Each complex entry occupies two scalar cells. The program uses scalar arithmetic, matrix multiplication, full QR and draws from a random tape. The output checker decodes the stored words exactly.

## Operations and Storage

Colbrook’s analysis gives $O(n^3\log^2(n/(\delta p)))$ work with classical matrix kernels. NLAlib also bounds the instruction count of its own program, counting each matrix multiplication or QR call as one instruction. [Colbrook, work analysis](https://arxiv.org/html/2611.29923v1#S9.SS3)

{{ statement:spectral-subdivision-instruction-count }}

For the $n=1000$ example above, the depth cap is $L=276$ and the Newton iteration cap is $c=174$ per cut. The resulting upper bound is about $5.56\times10^{18}$ native instructions. Counting the program’s buffers gives at most **28,005,015 scalar cells** including input, output and scratch space, plus the workspace of one matrix kernel. [Level allocations](https://github.com/NLA-lib/NLAlib/blob/880e39b6538872bef8ab6f87acd6347d63cca41b/NLAlib/Eigensolvers/SpectralSubdivision/Alg.lean) · [Split allocations](https://github.com/NLA-lib/NLAlib/blob/880e39b6538872bef8ab6f87acd6347d63cca41b/NLAlib/Eigensolvers/SpectralSubdivision/Split.lean)

## Mathematical method

{{ generated:mathematical-method }}

{{ generated:source-guides }}

[Palomar proof archive](https://palomar-registry.org/entry?id=PALOMAR-2026-11-23-000003&version=1)
