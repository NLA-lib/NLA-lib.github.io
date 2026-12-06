---
uid: c4c95246-b768-591e-9acc-0d7479c59c31
kind: implementation
id: shah
algorithm: spectral-bisection
title: Shah’s randomized Hermitian eigensolver
summary: Shah's Hermitian eigensolver with an explicit precision bound, stored-word arithmetic, and certified resources.
status: ready
sections_collapsed: true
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

::: implementation-theorem
id: counted-diagonalization
label: Main theorem
title: Shah diagonalization on the counted run
input: |-
  A stored Hermitian matrix $A$ of order $n$ with $\|A\|_2\le R$, tolerance $\varepsilon$, failure budget $0<\theta\le1$, sign tolerance $\beta$, depth $L$, sign cap $c$ and a random tape.
output: A complex basis $U$ and real eigenvalue estimates $d$.
algorithm: |-
  Use shifted sign iterations and sampled QR to split each active node. Compress the children, then reconstruct the basis and undo the shifts on the upward traversal.
algorithm_sources:
- decl:NLAlib.SpectralBisection.bisectionProgram
models:
  float-machine:
    assumptions: |-
      For the counted accuracy theorem require $n\ge2$, $0<\varepsilon\le2^{-15}$, sufficient depth and sign fuel, exact bounded dimension literals and independent uniform and Gaussian samples. The [bit-count theorem](/explore/statements/f4d4d0ae-90be-549e-ada9-fcf1cc63b4af/) gives explicit precision thresholds and examples. The [combined theorem](#operation-count-accuracy) specifies the admissible machine precision, $\beta$, floor, range and primitive cost contracts.
    accuracy: |-
      The certified run completes within its resources on every tape. With probability at least $1-\theta$ the decoded factors satisfy $\|A-U\operatorname{diag}(d)U^{\mathsf H}\|_2\le2\varepsilon R$ and the singular values of $U$ lie in $[1-\varepsilon/3,1+\varepsilon/3]$.
    cost: |-
      Work and span include scalar instructions as well as $(L+1)(2c+11)T(n)$ matrix work for a monotone superadditive primitive majorant $T$. The [explicit polynomial](#operation-count-accuracy) prices the scalar part.
    operations:
    - name: Matrix kernels
      count: $\le (L+1)(2c+11)T(n)$
      guarantee: Total work charged to multiplication and QR across the recursion.
    - name: Scalar and structural instructions
      count: $\le (L+1)cP(n)+LQ(n)+S(n)$
      guarantee: |-
        The [three explicit cubic polynomials](#operation-count-accuracy) count the remaining instructions.
    - name: Tape words
      count: $(L+1)(n+4n^2)$
      guarantee: Exact number consumed, independent of splits.
    storage:
    - name: Scalar cells
      count: $6n^2L+32n^2+4nL+7n+2L+24+E(n)$ scratch
      details: |-
        $E(n)$ is the maximum declared multiplication or QR workspace over sizes through $n$. Add $4n^2+n+3$ supplied cells for resident payload.
    sources:
    - result:spectral-bisection-operation-count-accuracy
    - decl:NLAlib.SpectralBisection.bisectionRoutine_meets
    - decl:NLAlib.SpectralBisection.staticPeak_workspaceEnvelope_le
    - decl:NLAlib.SpectralBisection.initialBytes_add_staticPeak_workspaceEnvelope_le
    finite_execution:
      source: decl:NLAlib.Ops.RandomizedClaim.holds_finite
      statement: |-
        Fix the input and machine limits before sampling. The backend must pass index and word admission, have room for the certified resident payload and unit-cost instruction budget, and satisfy the claim's arithmetic and interpretation hypotheses. Its finite primitive contracts must hold on every tape of the specified law. The bounded run returns within its resource limits and satisfies both diagonalization bounds with probability at least $1-\theta$. [Randomized claim](/explore/library/declarations/NLAlib.SpectralBisection.countedBisectionClaim/)
::: end-implementation-theorem

## Worked example and scaling

**Precision and work.** Write $\Lambda=\log_2(n/(\varepsilon\theta))$. The sufficient mantissa length is $O(\Lambda)$. With classical cubic multiplication and QR, NLAlib’s worst-case work is $O(n^3\log(1/\varepsilon)\,\Lambda)$ for $n\ge2$, using the depth and sign-iteration limits in the precision theorem. The native bound includes scalar instructions and the declared work of the matrix kernels. [Precision theorem](#precision) · [Native work and accuracy theorem](#operation-count-accuracy)

**Example.** At $n=1000$, $R_0=1$, $\varepsilon=2^{-15}$ and $\theta=0.01$, **104 mantissa bits** suffice for reconstruction error at most $2^{-14}$ and singular values within $2^{-15}/3$ of one, jointly with probability at least 99%. The depth is 20 and the sign-iteration cap is 127. At these caps the native work bound is $999{,}199{,}043{,}169{,}780+5{,}565\,T(1000)$, where $T(1000)$ bounds the cost of one matrix kernel at order up to 1,000.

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
