---
uid: 18093f87-42c8-52fe-8f8f-1d428b506a86
kind: implementation
id: scaled
algorithm: plu
title: Scaled partial pivoting
summary: Cache original row norms once and transport them through row swaps.
status: ready
sections_collapsed: true
implementation_declarations:
- NLAlib.LU.factorScaled
- NLAlib.LU.scaledStep
- NLAlib.LU.scaledChoice
- NLAlib.LU.considerScaled
- NLAlib.LU.step
arithmetic_models:
- id: exact
  guarantees: >-
    Scalar arithmetic is exact after decoding, and comparisons agree with the decoded ordering. Stored index literals, index copies and bounded index queries return their specified natural values.
  arithmetic: exact
  program: stored-scalar
---

Cache original row norms once and transport them through row swaps.

::: implementation
schema: implementation/v1
id: plu-scaled-factorization
label: Main theorem
title: Scaled partial pivoting guarantee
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
  - name: $H$
    type: Length-$N$ row swap history
    details: Entry $H_k$ is a zero-based absolute current-position partner, not the final permutation. The abstract certificate
      uses exact decoded index words; the separate typed launch below uses unsigned storage.
  algorithm: |-
    The input is an $N\times N$ real matrix in column-major storage, with entry $(i,j)$ at offset $jN+i$. The source is read only. The caller supplies separate blank $N^2$-cell lower and upper output buffers; all residual and temporary buffers are scoped scratch. The routine copies the source before zero-filling the factors. Buffer capacity, liveness, and separation are part of the stored-execution contract.

    The row log $H_k$ records the selected **current-position** row at step $k$, with $k\le H_k<N$. It is a swap history, not the final permutation vector. Write $P=\texttt{luPivotPermutation}(H,N)$ for its composition. The permuted original matrix is $\mathbf{B}=\mathbf{A}.\texttt{submatrix}(P,\mathrm{id})$.

    `NLAlib.LU.factorScaled` caches each **original** row's finite Pi norm,
    $s_i=\|\mathbf{A}_{i,:}\|_\infty=\max_j |\mathbf{A}_{ij}|$, once before elimination. Scales follow row exchanges and are never recomputed from a Schur complement.

    ```text
    if N > 0:
        R = copy(A); L = zeros(N,N); U = zeros(N,N)
        scales[i] = max_j abs(R[i,j])       # scalar row scans, original copy
        for k = 0,...,N-1:
            r = k; b = abs(R[k,k]); s = scales[k]
            for i = k+1,...,N-1:
                a = abs(R[i,k]); t = scales[i]
                if s == 0:
                    if a > 0: r=i; b=a; s=t
                else:
                    left = a*s; right = b*t
                    if right < left: r=i; b=a; s=t
            swap rows k,r of R and L
            swap columns k,k of R and U
            swap scales[k],scales[r]
            H[k] = r
            scalar_step(k)
    return L,U,H
    ```

    The residual and cached scales share a scoped $N^2+N$-cell arena; one extra selected-index word is reused. Cross products implement the ratio comparison without executing a quotient. Zero original row scales imply zero residual rows, and the zero-incumbent branch avoids those products. Ties keep the first row. The mathematical selector maximizes $|\mathbf{R}_{ik}|/s_i$, using the real-field convention $0/0=0$.

    `scalar_step(k)` first writes `L[k,k] = 1`, divides the residual column tail by `R[k,k]` into `L[k+1:N,k]`, and copies `R[k,k:N]` into the upper row. A zero pivot writes zero lower-tail literals and skips division. For a nonzero pivot it then saves the **whole** pivot column `c` and row `r`, forms `a = (-1)/R[k,k]`, and updates the **whole** residual, column by column:

    ```text
    for j = 0,...,N-1:
        t = a * r[j]
        for i = 0,...,N-1:
            R[i,j] = R[i,j] + t * c[i]
    ```

    At a zero pivot this residual update is skipped. The saved operands and the displayed multiplication order matter in the rounded model. This is the actual scalar tree, including retired rows and columns.
  algorithm_sources:
  - decl:NLAlib.LU.factorScaled
  - decl:NLAlib.LU.scaledStep
  - decl:NLAlib.LU.scaledChoice
  - decl:NLAlib.LU.considerScaled
  - decl:NLAlib.LU.step
work:
  cost: |-
    The actual program's instruction polynomial evaluates to
    $$W(N)=22N^3+479N^2+707N+109.$$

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
      guarantee: Branch tests use decoded comparison contracts. Pivoting programs also read and copy the exact recorded
        partner indices; all these queries are included in the full budget.
    - name: Structure and addressing
      guarantee: Frames, loop control, calls, indexing, address formation and scoped allocations are charged by the instruction
        model.
space:
  storage:
  - name: Abstract unit-width cell
    count: $\leq 4N^2+4N+5$ cells
    details: This is the format used by the existing real-word certificate. The count includes blank output capacity
      and is not a claim that an arbitrary real occupies one native byte.
    parts:
    - name: Supplied source and output capacities
      count: $3N^2+N$ cells
    - name: Additional scoped scratch
      count: $\leq N^2+3N+5$ cells
  memory_notes: The source, buffer extents and tape position are preserved by the declared output frame; scoped scratch
    is released. A concrete scalar byte width has not been chosen for this abstract certificate. Native integer-pivot
    launch formats and their checked byte budgets are presented separately below.
result:
  assumptions: Supply the original input, admissible dimensions, live buffers, blank output capacities and the separation
    required by the declared routine interface. The selected arithmetic model supplies the additional hypotheses below.
    Let $P$ be the permutation obtained by replaying the actual row swap history $H$ in order. Write $\mathbf{B}_{ij}=\mathbf{A}_{P(i),j}$.
  sources:
  - decl:NLAlib.LU.ScaledCertification.eval_countPoly_program
  - decl:NLAlib.LU.ScaledCertification.staticPeak_program_le
models:
  exact:
    contract:
      certified_model:
        profile: scalar-index-exact
        algorithm: NLAlib.LU.ScaledCertification.algorithm
    result:
      assumptions: |-
        Scalar operations satisfy `ExactModel`; comparisons agree with decoded real values. Pivoted routines also require exact stored-index literals, bounded stored-index queries and any index copies used by the selected tree (`IsIndexLit`, `IsToNat`, `IsIndexCopy`). The boxed certificates instantiate the scalar/index profile over real words with exact arithmetic.

        For the finite-execution part of the boxed certificate, also require successful `Inputs.checkSize` admission, legal initial words, the backend's `FinitePrimitives` contracts, and payload/instruction caps covering the published specification. These are admission and primitive hypotheses; a successful run is a conclusion.
      accuracy: |-
        For every original matrix, including singular matrices, zero rows, and order zero, the actual row history gives $\mathbf{B}$ and the returned factors equal $\texttt{luLower}(\mathbf{B})$ and $\texttt{luUpper}(\mathbf{B})$, with $\mathbf{B}=\mathbf{L}\mathbf{U}$. The output also satisfies `HasScaledPivotPrefix B N`, recording the completed weighted pivot property relative to original row norms. No nonzero original-pivot or successful-run assumption is required.
        The output includes the actual active-index log, canonical factors of the corresponding original row permutation, reconstruction, and the weighted pivot property. It does **not** assert a uniform unweighted bound $|\mathbf{L}_{ij}|\le1$: fixed-scale pivoting can produce larger multipliers.
        At $N=0$ the outer guard skips every call and allocation; all factors and the log are empty. A zero pivot writes zero lower-tail literals and skips unsafe reciprocal/division.

        At those admitted finite sizes, `algorithm_checked` also supplies an actual successful bounded execution. Its output obeys the same numerical specification, all reached index/address accesses are safe, and its observed memory and instruction log obey both the specification and the selected machine caps.
      sources:
      - decl:NLAlib.LU.factorScaled_meets
      - decl:NLAlib.LU.factorScaledSpec
      - decl:NLAlib.LU.ScaledCertification.algorithm_checked
      - decl:NLAlib.Ops.Algorithm.finiteOutcome
      - decl:NLAlib.Ops.Specification.FiniteOutcome.machineBounds
::: end-implementation

## Lean implementation

{{ generated:implementation-source }}

## Typed integer-pivot launch

::: implementation
schema: implementation/v1
id: plu-scaled-integer-launch
label: Conditional theorem
title: Typed scalar storage and unsigned pivot history
procedure:
  input:
  - name: $\mathbf A$
    type: Stored scalar $N\times N$ source
  - name: $P,w$
    type: Scalar profile and unsigned index width
  - name: $L$
    type: Finite index, payload-byte and instruction caps
  output:
  - name: $\mathbf L$
    type: Scalar lower factor
  - name: $\mathbf U$
    type: Scalar upper factor
  - name: $H$
    type: Exact unsigned row-swap partners
  algorithm: |-
    Run the same displayed factorization tree through `NLAlib.LU.IntegerPivots.factor` with the `scaled` policy.

    `ScalarInteger.Profile.run` resolves scratch formats from their operand uses, validates buffer tags, and executes through `TypedMemory.run` and `Program.execBounded`. Index literals and index copies target unsigned cells; numerical arithmetic targets scalar cells.
  algorithm_sources:
  - decl:NLAlib.LU.IntegerPivots.factor
  - decl:NLAlib.Ops.ScalarInteger.Profile.run
  - decl:NLAlib.Ops.Stmt.resolveScratch
work:
  cost: The returned execution state contains the observed instruction log, charged operation counts, work and sequential
    span. The bounded executor enforces $\mathtt{out.log.length}\le L_{\mathrm{instructions}}$. This is the typed launch's
    actual accounting; the earlier abstract-cell polynomial is not being relabeled as a machine throughput or per-format
    byte theorem.
  operations:
  - name: Checked instruction log
    count: $\leq L_{\mathrm{instructions}}$
    unit: instructions
    guarantee: The cap includes source indexing, address formation, control and allocation, as well as scalar operations
      and unsigned stores/loads/copies.
  - name: Unsigned pivot stores, loads and copies
    guarantee: Admitted stored values are exact integers below $2^w$. These operations preserve their integer representation;
      they are not rounded scalar arithmetic.
space:
  peak_memory: $B_0+S_{\mathrm{bytes}}\leq L_{\mathrm{payload}}$
  storage:
  - name: Numerical scalar format
    count: $3N^2$ supplied elements
    details: Each scalar element has $s=\mathtt{P.scalar.bytes}$ payload bytes. This format is chosen by the backend;
      it is not automatically binary64.
    parts:
    - name: Original matrix and factor buffers
      count: $3N^2$ elements
  - name: Unsigned index format
    count: $N$ supplied elements
    details: '`IntegerMemory.indexFormat w` stores exact unsigned integers below $2^w$. Its width is $b_w=\max(1,\lceil
      w/8\rceil)$ payload bytes per element; it is independent of the scalar significand.'
    parts:
    - name: Row swap history
      count: $N$ elements
  memory_notes: |-
    With exactly the displayed caller capacities, $B_0=3N^2s+Nb_w$ bytes. Larger resident buffers are charged at their full declared lengths. Here $S_{\mathrm{bytes}}=\mathtt{out.peak}$ is the observed peak additional payload, including scratch in its resolved formats and declared primitive workspace. The earlier abstract scratch-cell bound is not a proved per-format byte partition for this typed launcher. Payload accounting excludes host object headers and runtime/container overhead. These are declared-format payloads; the generic scalar profile does not supply a concrete scalar encoding.

    A raw zero-order factorization can be a no-op, but the typed launcher still validates its layout and finite limits; the raw no-op theorem does not remove those checks.
result:
  sources:
  - decl:NLAlib.Ops.TypedMemory.checked_of_run
  - decl:NLAlib.Ops.Program.execution_of_execBounded
  - decl:NLAlib.Ops.IntegerMemory.indexFormat
  - decl:NLAlib.Ops.IntegerMemory.load_store
models:
  exact:
    result:
      assumptions: |-
        Supply a `ScalarInteger.Profile` with scalar format `P.scalar` and a distinct unsigned format `IntegerMemory.indexFormat w`; the latter represents exactly `Fin (2^w)`. Require matching integer-register limits `L.indexValues = 2^w`, the readable original source, sufficient output capacities and the profile's typed layout. **Assume the particular `IntegerPivots.factor` call returned `.ok out`.** Its index/address, payload and instruction checks therefore passed.

        Scalar operations must implement the exact reference machine (`ExactModel` and operation equality), and comparisons must agree with decoded values.
      accuracy: The decoded actual factors and history buffers satisfy this policy's exact factorization specification
        stated above, including its actual row/column permutation and its policy-specific multiplier or weighted-pivot
        guarantees. This is conditional numerical correctness of the accepted typed launch; it does not prove that every
        input passes arbitrary finite limits.
      sources:
      - decl:NLAlib.LU.IntegerPivots.factor_post
::: end-implementation

## Operations and Storage

Work and sequential span count full unit-cost structural instructions: scalar operations, comparisons, index queries, addressing, loops, calls, and allocation. Storage is in abstract unit-width cells. Caller storage includes the original matrix and blank output capacities; scratch is additional. These are bounds on the actual Ops tree, including order zero, rather than floating-point operation counts or elapsed-time estimates.


::: theorem decl:NLAlib.LU.ScaledCertification.eval_countPoly_program name="Instruction work and span"
The actual program's instruction polynomial evaluates to
$$W(N)=22N^3+479N^2+707N+109.$$
:::

::: theorem decl:NLAlib.LU.ScaledCertification.staticPeak_program_le name="Additional scratch"
Additional scratch is at most $N^2+3N+5$ cells. The caller supplies $3N^2+N$ resident cells, including all blank outputs.
:::

::: theorem decl:NLAlib.LU.ScaledCertification.algorithm_checked name="Exact stored-program certificate"
Under exact arithmetic, the concrete boxed `Algorithm` checks its specification, work, confinement, and additional-space bounds on its declared original-input domain. This certificate accounts for the actual program and its input/output capacities.
:::

## Accuracy

::: theorem decl:NLAlib.LU.factorScaled_meets name="Exact fixed-scale factorization"
For every original matrix, including singular matrices, zero rows, and order zero, the actual row history gives $B$ and the returned factors equal $\texttt{luLower}(B)$ and $\texttt{luUpper}(B)$, with $B=LU$. The output also satisfies `HasScaledPivotPrefix B N`, recording the completed weighted pivot property relative to original row norms. No nonzero original-pivot or successful-run assumption is required.
:::

::: definition decl:NLAlib.LU.factorScaledSpec name="Weighted output contract"
The output includes the actual active-index log, canonical factors of the corresponding original row permutation, reconstruction, and the weighted pivot property. It does **not** assert a uniform unweighted bound $|L_{ij}|\le1$: fixed-scale pivoting can produce larger multipliers.
:::

At $N=0$ the outer guard skips every call and allocation; all factors and the log are empty. A zero pivot writes zero lower-tail literals and skips unsafe reciprocal/division.

## Not yet presented

This page offers exact arithmetic. A rounded guarantee for the cross-product selector would require an additional analysis of pivot quality and arithmetic range.


## Mathematical method

{{ generated:mathematical-method }}
