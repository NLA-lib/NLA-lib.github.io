---
kind: implementation
id: semidefinite
algorithm: cholesky
title: Zero-guarded semidefinite factorization
summary: Exact right-looking Cholesky includes singular PSD matrices by skipping division at zero pivots.
status: ready
sections_collapsed: true
arithmetic_models:
- id: exact
  guarantees: >-
    Scalar arithmetic is exact after decoding, and comparisons agree with the decoded ordering.
  arithmetic: exact
  program: stored-scalar
implementation_declarations:
- NLAlib.Cholesky.semidefiniteRightLooking
- NLAlib.Cholesky.semidefiniteRightWithScratch
- NLAlib.Cholesky.rightLoopTotal
- NLAlib.Cholesky.rightStepTotal
- NLAlib.Cholesky.rightStep
---

Exact right-looking Cholesky includes singular PSD matrices by skipping division at zero pivots.

::: implementation
schema: implementation/v1
id: cholesky-semidefinite-factorization
label: Main theorem
title: Zero-guarded semidefinite factorization guarantee
procedure:
  input:
  - name: $\mathbf A$
    type: Stored $N\times N$ real matrix
    details: 'Column-major, one numerical word per entry: offset $jN+i$. The source is retained by the declared separated
      interface.'
  - name: $N$
    type: Nonnegative matrix order
  output:
  - name: $\mathbf L$
    type: Stored $N\times N$ lower factor
  algorithm: |-
    `NLAlib.Cholesky.semidefiniteRightLooking` reads a real PSD matrix $\mathbf A$ and writes its canonical square lower factor $\mathbf L$. Source and output each occupy $N^2$ column-major words, with $(i,j)$ at offset $jN+i$.

    ```text
    if N > 0:
        allocate R[N*N]; copy A to R; fill L with literal zeros
        for k = 0,...,N-1:
            if R[k,k] == 0:
                fill L[k:N,k] with literal zeros
            else:
                t = sqrt(R[k,k])
                copy R[k+1:N,k] to L[k+1:N,k]
                divide the copied suffix by t; L[k,k] = t
                save c = R[:,k] and r = R[k,:]
                a = literal(-1) / R[k,k]
                for j = 0,...,N-1:
                    s = a * r[j]
                    for i = 0,...,N-1:
                        v = s * c[i]
                        R[i,j] = R[i,j] + v
        release scoped scratch
    ```

    A zero pivot skips both normalization and the residual update. For PSD input the corresponding active residual column is zero, so this branch remains mathematically valid. Nonzero pivots are positive. The source is copied before factor initialization; the separate write theorem permits source/output overlap. At $N=0$ the raw body reads no operands, allocates nothing and preserves memory, even for arbitrary raw handles.
  algorithm_sources:
  - decl:NLAlib.Cholesky.semidefiniteRightLooking
  - decl:NLAlib.Cholesky.semidefiniteRightWithScratch
  - decl:NLAlib.Cholesky.rightLoopTotal
  - decl:NLAlib.Cholesky.rightStepTotal
  - decl:NLAlib.Cholesky.rightStep
work:
  cost: |-
    The evaluated tree polynomial is
    $$W(N)=22N^3+121N^2+198N+56.$$
    This bounds abstract work and sequential span including tests, addressing and structural instructions. Zero branches may execute less work; the bound includes them.

    The polynomial bounds full unit-cost instructions and sequential span, including comparisons, addressing, calls, loop control and allocation. It is not a floating-point operation count, parallel span theorem or native elapsed-time estimate.
  operations:
  - name: All charged instructions
    count: $\leq W(N)$
    unit: instructions
    guarantee: The source-tree polynomial above bounds the complete instruction budget, not just the arithmetic calls.
    operations:
    - name: Scalar arithmetic and copies
      guarantee: The displayed loops use separate arithmetic calls and saved operands, in their actual order. Correctness
        and range conditions are those of the selected model.
    - name: Comparisons and stored-index queries
      guarantee: Required branch tests use the declared decoded comparison contracts and are included in the full budget.
    - name: Structure and addressing
      guarantee: Frames, loop control, calls, indexing, address formation and scoped allocations are charged by the instruction
        model.
space:
  storage:
  - name: Abstract unit-width cell
    count: $\leq 3N^2+2N+3$ cells
    details: This is the format used by the existing real-word certificate. The count includes blank output capacity
      and is not a claim that an arbitrary real occupies one native byte.
    parts:
    - name: Supplied source and output capacities
      count: $2N^2$ cells
    - name: Additional scoped scratch
      count: $\leq N^2+2N+3$ cells
  memory_notes: The source, buffer extents and tape position are preserved by the declared output frame; scoped scratch
    is released. A concrete scalar byte width has not been chosen for this abstract certificate. Numerical word formats
    and finite launch admission are separate from this abstract cell bound.
result:
  assumptions: Supply the original input, admissible dimensions, live buffers, blank output capacities and the separation
    required by the declared routine interface. The selected arithmetic model supplies the additional hypotheses below.
  sources:
  - decl:NLAlib.Cholesky.SemidefiniteCertification.eval_countPoly_program
  - decl:NLAlib.Cholesky.SemidefiniteCertification.staticPeak_program_le
models:
  exact:
    contract:
      certified_model:
        profile: scalar-index-exact
        algorithm: NLAlib.Cholesky.SemidefiniteCertification.algorithm
    result:
      assumptions: |-
        The scalar machine satisfies `ExactModel`, the interpreter satisfies `IsScalar`, and its zero comparison satisfies `IsCmp`. The input condition is $\mathbf A\succeq0$; no invertibility or nonzero-pivot hypothesis is required. The zero matrix, singular matrices and order zero are included.

        For the finite-execution part of the boxed certificate, also require successful `Inputs.checkSize` admission, legal initial words, the backend's `FinitePrimitives` contracts, and payload/instruction caps covering the published specification. These are admission and primitive hypotheses; a successful run is a conclusion.
      accuracy: |-
        Every real PSD input is factored successfully. The actual output equals `choleskyLower` of the original input, is lower triangular with **nonnegative** diagonal, and satisfies $\mathbf A=\mathbf L\mathbf L^{\mathsf T}$. Stored upper words are literal zeros. Only the output changes; source and buffer extents are retained, scratch is released, and the tape position is restored. Success follows from the original PSD condition and local arithmetic contracts.

        At those admitted finite sizes, `algorithm_checked` also supplies an actual successful bounded execution. Its output obeys the same numerical specification, all reached index/address accesses are safe, and its observed memory and instruction log obey both the specification and the selected machine caps.
      sources:
      - decl:NLAlib.Cholesky.SemidefiniteCertification.algorithm_checked
      - decl:NLAlib.Ops.Algorithm.finiteOutcome
      - decl:NLAlib.Ops.Specification.FiniteOutcome.machineBounds
::: end-implementation

## Lean implementation

{{ generated:implementation-source }}

## Operations and Storage

::: theorem decl:NLAlib.Cholesky.SemidefiniteCertification.eval_countPoly_program name="Guarded scalar instruction work"
The evaluated tree polynomial is
$$W(N)=22N^3+121N^2+198N+56.$$
This bounds abstract work and sequential span including tests, addressing and structural instructions. Zero branches may execute less work; the bound includes them.
:::

::: theorem decl:NLAlib.Cholesky.SemidefiniteCertification.staticPeak_program_le name="Scratch and caller storage"
Additional scoped storage is at most $N^2+2N+3$ scalar cells. Source and blank factor capacities add $2N^2$, so total resident storage is bounded by $3N^2+2N+3$ cells. These bounds include the empty case and describe the sequential abstract machine.
:::

## Accuracy

::: theorem decl:NLAlib.Cholesky.SemidefiniteCertification.algorithm_checked name="Singular-inclusive exact certificate"
Every real PSD input is factored successfully. The actual output equals `choleskyLower` of the original input, is lower triangular with **nonnegative** diagonal, and satisfies $\mathbf A=\mathbf L\mathbf L^{\mathsf T}$. Stored upper words are literal zeros. Only the output changes; source and buffer extents are retained, scratch is released, and the tape position is restored. Success follows from the original PSD condition and local arithmetic contracts.
:::

## Not yet presented

This page presents the exact guarded program. The relative and finite-range results on the ordinary positive-definite page do not establish rounded success for this zero-testing tree.


## Mathematical method

{{ generated:mathematical-method }}
