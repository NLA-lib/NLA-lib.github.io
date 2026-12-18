---
uid: a3ce44c0-c010-5c89-92ae-a0bc3dac2aee
kind: implementation
id: standard
algorithm: lu
title: Unpivoted elimination
summary: Stored scalar Gaussian elimination with original nonzero Gaussian pivots.
status: ready
sections_collapsed: true
implementation_declarations:
- NLAlib.LU.factor
- NLAlib.LU.step
- NLAlib.LU.materializeColumn
- NLAlib.LU.schurStep
arithmetic_models:
- id: exact
  guarantees: >-
    Scalar arithmetic is exact after decoding, and comparisons agree with the decoded ordering.
  arithmetic: exact
  program: stored-scalar
---

Stored scalar Gaussian elimination with original nonzero Gaussian pivots.

::: implementation
schema: implementation/v1
id: lu-standard-factorization
label: Main theorem
title: Unpivoted elimination guarantee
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
  - name: $\mathbf U$
    type: Stored $N\times N$ upper factor
  algorithm: |-
    The input is an $N\times N$ real matrix in column-major storage, with entry $(i,j)$ at offset $jN+i$. The source is read only. The caller supplies separate blank $N^2$-cell lower and upper output buffers; all residual and temporary buffers are scoped scratch. The routine copies the source before zero-filling the factors. Buffer capacity, liveness, and separation are part of the stored-execution contract.

    The routine `NLAlib.LU.factor` performs:

    ```text
    R = copy(A); L = zeros(N,N); U = zeros(N,N)
    for k = 0,...,N-1:
        scalar_step(k)
    return L,U
    ```

    `scalar_step(k)` first writes `L[k,k] = 1`, divides the residual column tail by `R[k,k]` into `L[k+1:N,k]`, and copies `R[k,k:N]` into the upper row. A zero pivot writes zero lower-tail literals and skips division. For a nonzero pivot it then saves the **whole** pivot column `c` and row `r`, forms `a = (-1)/R[k,k]`, and updates the **whole** residual, column by column:

    ```text
    for j = 0,...,N-1:
        t = a * r[j]
        for i = 0,...,N-1:
            R[i,j] = R[i,j] + t * c[i]
    ```

    At a zero pivot this residual update is skipped. The saved operands and the displayed multiplication order matter in the rounded model. This is the actual scalar tree, including retired rows and columns.
  algorithm_sources:
  - decl:NLAlib.LU.factor
  - decl:NLAlib.LU.step
  - decl:NLAlib.LU.materializeColumn
  - decl:NLAlib.LU.schurStep
work:
  cost: |-
    The actual program's instruction polynomial evaluates to
    $$W(N)=22N^3+141N^2+241N+46.$$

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
    count: $\leq 4N^2+2N+3$ cells
    details: This is the format used by the existing real-word certificate. The count includes blank output capacity
      and is not a claim that an arbitrary real occupies one native byte.
    parts:
    - name: Supplied source and output capacities
      count: $3N^2$ cells
    - name: Additional scoped scratch
      count: $\leq N^2+2N+3$ cells
  memory_notes: The source, buffer extents and tape position are preserved by the declared output frame; scoped scratch
    is released. A concrete scalar byte width has not been chosen for this abstract certificate. Numerical word formats
    and finite launch admission are separate from this abstract cell bound.
result:
  assumptions: Supply the original input, admissible dimensions, live buffers, blank output capacities and the separation
    required by the declared routine interface. The selected arithmetic model supplies the additional hypotheses below.
  sources:
  - decl:NLAlib.LU.Certification.eval_countPoly_program
  - decl:NLAlib.LU.Certification.staticPeak_program_le
models:
  exact:
    contract:
      certified_model:
        profile: scalar-index-exact
        algorithm: NLAlib.LU.Certification.algorithm
    result:
      assumptions: |-
        Scalar operations satisfy `ExactModel`; comparisons agree with decoded real values. Pivoted routines also require exact stored-index literals and bounded stored-index queries (`IsIndexLit`, `IsToNat`). The boxed certificates instantiate the scalar/index profile over real words with exact arithmetic.

        For the finite-execution part of the boxed certificate, also require successful `Inputs.checkSize` admission, legal initial words, the backend's `FinitePrimitives` contracts, and payload/instruction caps covering the published specification. These are admission and primitive hypotheses; a successful run is a conclusion.
      accuracy: |-
        Assume every **original canonical Gaussian pivot** is nonzero:
        $\texttt{gaussState}(\mathbf{A},k)_{kk}\ne0$ for every $k<N$.
        The actual outputs equal $\texttt{luLower}(\mathbf{A})$ and $\texttt{luUpper}(\mathbf{A})$.
        Under this same original-input pivot condition, the certified output is unit lower triangular and upper triangular and satisfies $\mathbf{A}=\mathbf{L}\mathbf{U}$.
        The condition is vacuous at $N=0$, and the output factors are empty. Singular positive-order inputs are outside this certificate's domain, even though the scalar zero-pivot branches are defined.

        At those admitted finite sizes, `algorithm_checked` also supplies an actual successful bounded execution. Its output obeys the same numerical specification, all reached index/address accesses are safe, and its observed memory and instruction log obey both the specification and the selected machine caps.
      sources:
      - decl:NLAlib.LU.factor_meets
      - decl:NLAlib.LU.Certification.isLU_of_factorSpec_post
      - decl:NLAlib.LU.Certification.algorithm_checked
      - decl:NLAlib.Ops.Algorithm.finiteOutcome
      - decl:NLAlib.Ops.Specification.FiniteOutcome.machineBounds
::: end-implementation

## Lean implementation

{{ generated:implementation-source }}

## Operations and Storage

Work and sequential span count full unit-cost structural instructions: scalar operations, comparisons, index queries, addressing, loops, calls, and allocation. Storage is in abstract unit-width cells. Caller storage includes the original matrix and blank output capacities; scratch is additional. These are bounds on the actual Ops tree, including order zero, rather than floating-point operation counts or elapsed-time estimates.


::: theorem decl:NLAlib.LU.Certification.eval_countPoly_program name="Instruction work and span"
The actual program's instruction polynomial evaluates to
$$W(N)=22N^3+141N^2+241N+46.$$
:::

::: theorem decl:NLAlib.LU.Certification.staticPeak_program_le name="Additional scratch"
Additional scratch is at most $N^2+2N+3$ cells. The caller supplies $3N^2$ resident cells, including all blank outputs.
:::

::: theorem decl:NLAlib.LU.Certification.algorithm_checked name="Exact stored-program certificate"
Under exact arithmetic, the concrete boxed `Algorithm` checks its specification, work, confinement, and additional-space bounds on its declared original-input domain. This certificate accounts for the actual program and its input/output capacities.
:::

## Accuracy

::: theorem decl:NLAlib.LU.factor_meets name="Canonical unpivoted factors"
Assume every **original canonical Gaussian pivot** is nonzero:
$\texttt{gaussState}(A,k)_{kk}\ne0$ for every $k<N$.
The actual outputs equal $\texttt{luLower}(A)$ and $\texttt{luUpper}(A)$.
:::

::: theorem decl:NLAlib.LU.Certification.isLU_of_factorSpec_post name="Reconstruction"
Under this same original-input pivot condition, the certified output is unit lower triangular and upper triangular and satisfies $A=LU$.
:::

The condition is vacuous at $N=0$, and the output factors are empty. Singular positive-order inputs are outside this certificate's domain, even though the scalar zero-pivot branches are defined.

## Not yet presented

This page offers the reviewed exact model. A rounded guarantee for this unpivoted listing is not curated here.


## Mathematical method

{{ generated:mathematical-method }}
