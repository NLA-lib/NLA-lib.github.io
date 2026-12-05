---
uid: cec4f3b4-d43c-40ad-b55e-f9bbaca6b552
kind: implementation
id: colbrook
algorithm: spectral-subdivision
title: Colbrook’s randomized complex Schur solver
summary: A dense Ops program for general complex matrices, with an instruction bound and a certified check of the stored Schur factors.
status: ready
library_algorithm: spectral-subdivision
library_results: true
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

Given a complex square matrix $A$, NLAlib computes an upper triangular factor $T$ and a basis $Q$ so that $QTQ^*$ approximates $A$. The entries above the diagonal retain the couplings between Schur vectors. The caller can check the accuracy of both factors against the original input.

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

The instruction-count theorem covers every returned Ops execution, including a fallback. With order $n$, depth cap $L$ and Newton cap $c$, its bound is
$$
Lc(115n^4+814n^3+1323n^2+741n)+L(279n^3+686n^2+929n+174)+166n^2+29n+243 .
$$
It counts a dense matrix kernel as one call and charges each scanned block slot at the full matrix order. The five supplied buffers occupy $6n^2+3$ abstract cells. The independent output check runs after subdivision. [Instruction-count proof](https://github.com/NLA-lib/NLAlib/blob/880e39b6538872bef8ab6f87acd6347d63cca41b/NLAlib/Eigensolvers/SpectralSubdivision/OperationCount.lean)

## Accuracy

The native entry point `checkedRun` returns the final memory when the stored factors pass verification. Its check reads the original $A$ and the returned $Q,T$. With an exact rational decoder for the stored words, it checks triangularity and computes the squared Frobenius norms of the reconstruction and orthogonality errors. If the check passes at tolerance $\delta$, Lean proves that $T$ is exactly upper triangular and
$$
\|A-QTQ^*\|_2\le\delta,\qquad \|Q^*Q-I\|_2\le\delta .
$$
The completion flag alone records that the subdivision reached scalar blocks. A bound on the probability of producing accurate factors at the requested schedule and precision remains open for this implementation. [Checked execution and proof](https://github.com/NLA-lib/NLAlib/blob/880e39b6538872bef8ab6f87acd6347d63cca41b/NLAlib/Eigensolvers/SpectralSubdivision/OutputCheck.lean)

The grid analysis gives a probability bound for one source of failure. For any fixed $n$ points in the complex plane, the chance that a vertical or horizontal grid line comes within $r$ grid spacings of any point is at most $4n(r+e)$, assuming uniform offsets with rounding error at most $e$ grid spacings. The rank analysis bounds the error in the computed real trace even when the spectral projector is oblique.

{{ generated:results }}

## References

Colbrook describes the subdivision and analyzes the precision and probability of success in his arithmetic model. [Algorithm 1 and sections 7–9](https://arxiv.org/html/2611.29923v1) · [Palomar proof archive](https://palomar-registry.org/entry?id=PALOMAR-2026-11-23-000003&version=1)

{{ generated:source-guides }}

## Mathematical method

{{ generated:mathematical-method }}
