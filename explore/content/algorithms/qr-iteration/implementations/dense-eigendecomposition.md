---
uid: a9a7896a-65d9-5f54-9cef-c1ae09459adc
kind: implementation
id: dense-eigendecomposition
algorithm: qr-iteration
title: Dense eigendecomposition with Schur vectors
summary: Compute eigenvalues and eigenvectors of a general dense matrix by combining dense Schur with guarded triangular solves.
status: ready
sections_collapsed: true
library_algorithm: dense-eigendecomposition
library_results: false
arithmetic_models:
- id: bgs-iii-program
  arithmetic: standard
  program: bgs-iii-small-block
---

::: implementation-theorem
id: dense-eigenvectors
label: Main theorem
title: Dense eigendecomposition with a residual bound
input: |-
  Any dense complex matrix $A$ of order $N=n+1$, relative tolerance $0<\delta\le1$, failure probability $0<\varphi\le1$, and the prescribed Schur and eigenvector parameter words.
output: |-
  The matrix stores a Schur factor $T$. Its diagonal defines $D$. Separate buffers hold the accumulator, eigenvectors $V$ and a flag.
algorithm: |-
  Run the regularized dense Schur solver with the fixed BGS III small-block program. Compute eigenvectors of its upper triangular factor with guarded triangular solves and multiply by the Schur vectors. When the triangular factor has norm zero, copy the accumulator.
algorithm_sources:
- decl:NLAlib.Schur.denseEig
- decl:NLAlib.Schur.triEigvecStage
models:
  bgs-iii-program:
    assumptions: |-
      Use the admitted size and parameter schedule, standard rounding with exact bounded indices and comparisons, and $u\le u_E$ as defined by the solver. The measurable operations read only their assigned tape windows, with independent uniform and Gaussian draws on the prescribed streams.
    accuracy: |-
      With probability at least $1-\varphi$, the flag is zero and $V$ is invertible. The stored pair satisfies
      $$\|AV-VD\|_2\le\delta\|A\|_2\|V\|_2,\qquad \|VDV^{-1}-A\|_2\le\delta\|A\|_2.$$
      The condition number is at most $2\sqrt N B$ and the reported eigenvalues have gaps at least $\Gamma\|A\|_2/4$, with $B,\Gamma$ from the regularization schedule.
    cost: |-
      Work and span on every tape are bounded by the sum below. Counts use unit weights for primitives, tests and structural instructions. The input supplies the parameter words.
    operations:
    - name: Dense Schur solver
      count: $385382\,N^3(k+1)^4(n_r+n_q+1)(F+1)(T+1)^2$
      guarantee: The dimensions and iteration caps come from the certified schedule.
    - name: Eigenvector stage
      count: $10000N^3$
      guarantee: Includes the triangular solves and multiplication by the stored accumulator.
    - name: Composition
      count: '128'
      guarantee: Overhead of the wrapper.
    storage:
    - name: Six supplied buffers
      count: $6N^2+n_r+n_q+n_e+1$ real words
      details: |-
        Only the matrix, accumulator, eigenvector buffer and flag may change. The budget for peak memory adds the statically bounded scratch.
    sources:
    - decl:NLAlib.Schur.denseEigAlgorithm
    - decl:NLAlib.Schur.denseEigClaim
    - decl:NLAlib.Schur.denseEig_algorithm_measureReal_not_accepts_le
    - decl:NLAlib.Schur.denseEigWork
    - decl:NLAlib.Schur.eigSolverInputWords
    finite_execution:
      source: decl:NLAlib.Ops.RandomizedClaim.holds_finite
      statement: |-
        Fix the input and machine limits before sampling. The backend must pass index and word admission, have room for the certified resident payload and unit-cost instruction budget, and satisfy the claim's arithmetic and interpretation hypotheses. Its finite primitive contracts must hold on every tape of the specified law. With probability at least $1-\varphi$ the bounded execution meets its resource and write limits and returns eigenvectors and eigenvalues satisfying these residual, conditioning and separation bounds. [Randomized claim](/explore/library/declarations/NLAlib.Schur.denseEigClaim/)
::: end-implementation-theorem

## Related statements

{{ statement:entry-62747732-0492-51d7-8d9a-8add091ef4b9 }}

{{ statement:entry-711f7aa0-b0e8-5381-8ba3-f9b112b49525 }}

## Mathematical method

{{ generated:mathematical-method }}
