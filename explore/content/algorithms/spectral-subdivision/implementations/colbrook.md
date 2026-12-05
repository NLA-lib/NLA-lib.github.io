---
uid: cec4f3b4-d43c-40ad-b55e-f9bbaca6b552
kind: implementation
id: colbrook
algorithm: spectral-subdivision
title: Colbrook’s randomized complex Schur solver
summary: A dense Ops program for general complex matrices, with cubic work at the requested tolerance and certified errors for accepted Schur factors.
status: ready
library_algorithm: spectral-subdivision
library_results: false
result_ids:
- spectral-subdivision-checked-output
- spectral-subdivision-scheduled-work
- spectral-subdivision-cubic-work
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

Given a complex matrix $A$ of order $n$, a tolerance $\delta$, and a requested failure budget $p$, the native solver attempts a Schur factorization $A\approx QTQ^*$. Whenever its checker accepts, $T$ is exactly upper triangular and both $\|A-QTQ^*\|_2$ and $\|Q^*Q-I\|_2$ are at most $\delta$.

**Work.** NLAlib proves $O\!\left(n^3\log^2(n/(\delta p))\right)$ work for the native subdivision program with classical multiplication and QR. The bound includes runs that return the failure flag. The exact output check runs afterward. [Native work theorem](#theorem-spectral-subdivision-scheduled-work) · [Native accuracy theorem](#theorem-spectral-subdivision-checked-output)

**Example.** For $n=1000$, $\delta=2^{-15}$ and $p=0.01$, the selector gives 276 levels and 174 Newton steps per cut. At those caps the proved ceiling is **$1.451\times10^{16}\,\kappa$** work units, where $\kappa(1+k^3)$ bounds one dense kernel at order $k$. Both errors of an accepted output are at most $2^{-15}\approx3.052\times10^{-5}$. Proving that a stated precision gives the native solver 99% success remains open.

[Algorithm](#section-algorithm) · [Accuracy](#section-accuracy) · [Work and storage](#section-operations-and-storage)

## Algorithm

1. **Split.** Perturb the matrix and choose a random grid. Alternate vertical and horizontal cuts, using the matrix sign to isolate the eigenvalues on one side.
2. **Compress.** Visit the current blocks from largest to smallest. Estimate the projector’s rank from its trace. For an interior split, project Gaussian samples and use QR to build a basis.
3. **Assemble.** Apply each change of basis to the full matrix and accumulate it in $Q$. When every diagonal block has order one, the transformed matrix gives $T$.

{{ generated:implementation-source }}

## Accuracy

NLAlib checks reconstruction against the original matrix and orthogonality against the identity. It decodes the stored entries exactly and checks both squared Frobenius norms, which bound the corresponding squared spectral norms.

{{ statement:spectral-subdivision-checked-output }}

## Model of arithmetic

{{ generated:arithmetic-model-selector }}

Each complex entry occupies two scalar cells. The program uses scalar arithmetic, matrix multiplication, full QR and draws from a random tape. The output checker decodes the stored words exactly.

## Operations and Storage

A level takes a snapshot of the block lengths. Its $j$-th largest block fits in $\lfloor n/j\rfloor$ rows, and the program checks that bound before visiting it. The sum of the cubed size limits is at most $2n^3$. Selecting the blocks costs $O(n^2)$ per level. Both loop caps grow at most logarithmically with $n/(\delta p)$.

{{ statement:spectral-subdivision-scheduled-work }}

For a numerical request, evaluating the following bound at the actual caps gives the sharper ceiling used above.

{{ statement:spectral-subdivision-cubic-work }}

The five supplied buffers for the input, outputs, scales and status occupy $6n^2+3$ scalar cells, or 6,000,003 cells at $n=1000$. The algorithm also uses temporary buffers and the workspace of the supplied kernels.

## Mathematical method

{{ generated:mathematical-method }}

{{ generated:source-guides }}

For normalized inputs in Colbrook’s reference arithmetic and sampling model, the sufficient precision formula gives 3,301 mantissa bits at the example settings. [Published precision analysis](https://arxiv.org/html/2611.29923v1#S5.E29) · [Palomar proof archive](https://palomar-registry.org/entry?id=PALOMAR-2026-11-23-000003&version=1)
