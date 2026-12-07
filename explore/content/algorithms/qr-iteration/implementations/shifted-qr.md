---
uid: 23322f24-5357-53be-901e-cc9acfe0ac9c
kind: implementation
id: shifted-qr
algorithm: qr-iteration
title: Exact Hessenberg shifted QR (BGS I)
order: 1
summary: Computes eigenvalues of a separated, diagonalizable Hessenberg matrix in exact arithmetic. Ritz candidates and terminal eigenvalues come from two local spectral primitives.
status: ready
sections_collapsed: true
library_algorithm: shifted-qr
library_results: false
arithmetic_models:
- id: exact
  arithmetic: exact
search_aliases:
- Exact arithmetic (BGS I)
- Exact shifted QR solver
source_guides:
- docs/algorithms/Shifted-QR.md
---

Given an upper Hessenberg matrix with separated eigenvalues and bounded eigenvector conditioning, BGS I computes the eigenvalues of a nearby matrix, with multiplicity. The same run gives a directed forward-error bound for each computed eigenvalue.

[Input assumptions](#section-input-assumptions) · [Error guarantees](#section-output-guarantees) · [Cost and storage](#section-cost-and-storage)

::: implementation-theorem
id: exact-deflation
label: Main theorem
title: Exact shifted QR through deflation
input:
- name: $\mathbf{H}$
  type: Complex upper Hessenberg matrix of order $N$
- name: Parameters
  type: Five parameter words
- name: Output storage
  type: Space for $N$ complex values
output:
- name: Eigenvalues
  type: Initialized list of $N$ complex outputs, counted with multiplicity
algorithm: |-
  Obtain Ritz candidates, test shifted steps, search exceptional shifts when necessary and split at a small subdiagonal entry. Use the local eigensolver on terminal blocks.

  ```text
  put the full matrix block on the worklist
  while a block remains:
      if its order is at most k:
          call smallEig and store every eigenvalue, with multiplicity
      otherwise:
          scan for a subdiagonal coupling of magnitude at most tau
          while no split is found and the iteration budget remains:
              obtain k Ritz candidates for the trailing block
              try repeated shifted QR steps with each candidate
              if none passes the decoupling or contraction test:
                  select a promising candidate using inverse-row norms
                  try it, then stream the exceptional-shift grid
              retain the selected QR result and scan again
          split at the detected coupling and enqueue the children
  ```
algorithm_sources:
- decl:NLAlib.ShiftedQR.deflationProgram
- decl:NLAlib.ShiftedQR.scalarDecouple
models:
  exact:
    assumptions: |-
      Assume the [admitted input inequalities](#section-input-assumptions) on conditioning, separation, tolerance, shift degree $k=2^m$, loop cap $F$ and grid size $M$. The model provides exact scalar operations, Ritz and local eigenvalue contracts, with priced work and workspace.
    accuracy: |-
      The output is the spectrum of $\mathbf{H}+\mathbf{E}$ with $\|\mathbf{E}\|_2\le(N-1)\delta\|\mathbf{H}\|_{\rm F}$. Each output is within $B(N-1)\delta\|\mathbf{H}\|_{\rm F}/2$ of some input eigenvalue (a directed forward bound).
    cost: |-
      Work and span are each at most $17205\,b^{14}(1+K(b^5))$, where $b=N+m+k+F+M+1$ and $K$ takes the maximum supplied cost over kernel shapes of arity at most two.
    storage:
    - name: Real words
      count: $2N^2+5+2N$ supplied
      details: |-
        The full resident manifest adds program scratch and the supplied spectral primitive workspace.
    sources:
    - decl:NLAlib.ShiftedQR.countedDeflationAlgorithm
    - decl:NLAlib.ShiftedQR.exactPolynomialWork_eq
    - decl:NLAlib.ShiftedQR.forwardDeflationAlgorithm
    finite_execution:
      source: decl:NLAlib.ShiftedQR.countedDeflationAlgorithm_work_le_and_forwardOutput
      statement: |-
        For a bounded machine, the exact primitive contracts must also hold for finite execution. The input must pass index and word admission, and the certified payload and unit instruction budgets must fit. Under those launch conditions the finite executor returns the same backward and forward guarantees, with the resident payload, work and span bounded on that execution.
operations:
- name: Ritz selection and terminal eigensolves
  count: Order at most $k$
  guarantee: |-
    Each primitive has supplied work and workspace. The Ritz operation views the active matrix and returns candidates for its trailing block.
::: end-implementation-theorem

## Algorithm

Complex entries are stored as adjacent real and imaginary words, by columns. For matrix order $N$, shift degree $k=2^m$, and tolerance $\delta$, the solver computes $\tau=\delta\|\mathbf{H}\|_{\mathrm F}$ from its input and processes active diagonal blocks.

The input assumptions ensure that a required split is found within the budget. Splitting logically discards a small coupling; the backward-error witness accounts for it. The program retains that entry's physical words in the matrix arena.

Zero input pairs produce identity Givens rotations. Inverse-row solves test pivots and return either the inverse-row result or a singularity flag. The enclosing strategy handles these cases; the theorem does not assume a successful run or that all candidate shifts are nonsingular.

## Model of arithmetic

{{ generated:arithmetic-model-selector }}

## Operation model and spectral primitives

The exact operation model includes real arithmetic, square root, copies, comparisons, dimension literals, and bounded natural-index conversion. It also includes these two operations:

| Primitive | Required guarantee | Use in the solver |
| --- | --- | --- |
| `ritz` | Return $k$ complex candidates satisfying the stated $\theta$-optimal Ritz condition for admissible Hessenberg inputs | Shift selection; the reference routine uses exact eigenvalues of the trailing $k\times k$ block |
| `smallEig` | Return every eigenvalue of the supplied block, with algebraic multiplicity | Terminal blocks of order at most $k$ |

Every spectral problem used by the full driver has order at most $k$. The `ritz` interface receives the active matrix and requested degree; the reference routine extracts its trailing block. Neither primitive supplies a completed QR step, a successful search, or a deflation result. Primitive work and workspace are explicit operation-model parameters.

{{ statement:nlalib-shiftedqr-kernelroutines-a68765a4 }}

## Input assumptions

The caller supplies a complex upper Hessenberg matrix, parameter words $[B,\theta,\alpha,\gamma,\delta]$, and output capacity. Initial reduction to Hessenberg form is outside this program.

| Assumption | Meaning |
| --- | --- |
| Diagonalization $\mathbf{H}\mathbf{V}=\mathbf{V}\operatorname{diag}(d)$ with invertible $\mathbf{V}$ and $2\kappa(\mathbf{V})\le B$ | Bounds eigenvector conditioning, with room for perturbations during deflation |
| $g>0$ and $|d_i-d_j|\ge g$ for $i\ne j$ | Provides eigenvalue separation |
| $m\ge1$, $k=2^m$, $\theta,\alpha\ge1$, and $B^{4m}\le\alpha^k$ | Sets the shift degree and search factors |
| $0<\gamma<1$ and $\delta>0$ | Sets contraction and tolerance |
| $(N-1)\tau\le g/(8NB)$ and $(N-1)\tau\le\|\mathbf{H}\|_2$ | Controls accumulated deflation perturbations |
| Sufficient iteration budget $F$ and the prescribed grid size $M$ | Makes the capped search find a split |

The exact budget and grid inequalities, along with storage-shape conditions, are in the source guide and the full solver interface below. These are mathematical input assumptions, rather than assumptions about execution succeeding.

## Output guarantees

{{ statement:nlalib-shiftedqr-forwarddeflationalgorithm-3677cbb0 }}

## Cost and storage

{{ statement:nlalib-shiftedqr-counteddeflationalgorithm-aaf66e60 }}

Instruction counts, scratch, and resident memory retain the detailed program-manifest bounds. Scratch includes declared primitive workspace; resident payload also includes the supplied $2N^2+5+2N$ real-word cells. Scoped buffers are released and the tape position is unchanged.

Some useful component scratch bounds, excluding caller-owned inputs and outputs, are:

| Component | Stored real-word scratch |
| --- | ---: |
| One shifted step | $2N^2+14$ |
| Repeated shifts or a stored shift list | $4N^2+14$ |
| Streaming exceptional-shift search | $4N^2+14$ |

Primitive workspace is accounted for separately by the model and included in the full certificate. These component bounds are not a storage formula for the complete worklist.

## Full solver interface

{{ statement:nlalib-shiftedqr-exactdeflationalgorithm-80c3e8b3 }}

## Step interface

{{ statement:nlalib-shiftedqr-stepalgorithm-0dbb2cc9 }}

## Source guide

{{ generated:source-guides }}

## Mathematical method

{{ generated:mathematical-method }}
