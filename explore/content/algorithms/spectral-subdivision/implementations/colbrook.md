---
uid: cec4f3b4-d43c-40ad-b55e-f9bbaca6b552
kind: implementation
id: colbrook
algorithm: spectral-subdivision
title: Colbrook’s randomized complex Schur solver
summary: A dense Ops program for general complex matrices, with cubic work at the requested tolerance and certified errors for accepted Schur factors.
status: ready
sections_collapsed: true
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

::: implementation-theorem
id: checked-subdivision
label: Main theorem
title: Accepted native Schur factors and scheduled subdivision work
input: |-
  An $n\times n$ complex matrix $A$, rational tolerance $\delta$, requested failure budget $p$, scales and random tape.
output: On acceptance, the stored basis $Q$ and upper triangular factor $T$.
algorithm: |-
  Perturb and split on a random grid, compress using sign projectors and full QR, and accumulate transformations. Decode the output and check both squared Frobenius errors against the original input.
algorithm_sources:
- decl:NLAlib.SpectralSubdivision.schurProgram
models:
  dense-ops:
    assumptions: |-
      The accuracy assertion requires that the exact rational decoder and checker accept the run. The scheduling bound uses $n\ge1$, $0<\delta,p<1/2$ and dense primitive work at most $\kappa(1+k^3)$ for $\kappa\ge1$.
    accuracy: |-
      Acceptance implies an exactly upper triangular $T$, $\|A-QTQ^*\|_2\le\delta$, and $\|Q^*Q-I\|_2\le\delta$. The requested failure budget enters the schedule. A lower bound on the probability that the native checker accepts remains open.
    cost: |-
      For $B=1+\lceil\log_2 n\rceil+\lceil\log_2(1/\delta)\rceil+\lceil\log_2(1/p)\rceil$, a returned subdivision run (including fallback) costs at most $6906603958\,\kappa n^3B^2$. This bounds the subdivision stage; the final check is separate.
    storage:
    - name: Scalar cells
      count: $6n^2+3$ supplied
      details: |-
        Five input, output, scale and status buffers. Temporaries and kernel workspace are additional.
    sources:
    - result:spectral-subdivision-checked-output
    - result:spectral-subdivision-scheduled-work
    - result:spectral-subdivision-cubic-work
    finite_execution:
      source: decl:NLAlib.SpectralSubdivision.checkedRunBounded_sound
      statement: |-
        If the bounded program returns and the rational checker accepts its output, $T$ is upper triangular and both spectral-norm errors are at most $\delta$. On that same execution the initial payload plus peak scratch fits the byte limit, and the execution log fits the instruction limit. The unit-cost source work on that run is at most the program's operation count. The independent rational checker runs outside these limits.
operations:
- name: Block scheduling
  count: $O(n^2)$ per level
  guarantee: Select the active blocks in decreasing size.
- name: Cubic kernel sizes
  count: $\sum_j\lfloor n/j\rfloor^3\le2n^3$ per level
  guarantee: |-
    Inner sign iterations also contribute their scheduled cap. The final posterior check has a separate cost.
::: end-implementation-theorem

## Worked example and scaling

**Work.** NLAlib proves $O\!\left(n^3\log^2(n/(\delta p))\right)$ work for the native subdivision program with classical multiplication and QR. The bound includes runs that return the failure flag. The exact output check runs afterward. [Native work theorem](#theorem-spectral-subdivision-scheduled-work) · [Native accuracy theorem](#theorem-spectral-subdivision-checked-output)

**Example.** For $n=1000$, $\delta=2^{-15}$ and $p=0.01$, the selector gives 276 levels and 174 Newton steps per cut. At those caps the proved ceiling is **$1.451\times10^{16}\,\kappa$** work units, where $\kappa(1+k^3)$ bounds one dense kernel at order $k$. Both errors of an accepted output are at most $2^{-15}\approx3.052\times10^{-5}$. Proving that a stated precision gives the native solver 99% success remains open.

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
