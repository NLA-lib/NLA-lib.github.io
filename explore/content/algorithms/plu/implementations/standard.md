---
uid: f3c63f17-5111-5a7d-b40a-026cbff974fb
kind: implementation
id: standard
algorithm: plu
title: Partial pivoting
summary: First-maximum active-column pivoting with exact and rounded guarantees.
status: ready
sections_collapsed: true
implementation_declarations:
- NLAlib.LU.factorPartial
- NLAlib.LU.partialChoice
- NLAlib.LU.factorRowPivoted
- NLAlib.LU.pivotedStep
- NLAlib.LU.step
arithmetic_models:
- id: exact
  analyses: [plu/bounds]
  guarantees: >-
    Scalar arithmetic is exact after decoding, and comparisons agree with the decoded ordering. Stored index literals, index copies and bounded index queries return their specified natural values.
  arithmetic: exact
  program: stored-scalar
- id: standard
  guarantees: >-
    Scalar results satisfy $|\widehat t-t|\le u|t|$ with unit roundoff $u$. Comparisons of decoded words are exact. Natural literals are exact through the declared literal bound. Stored index literals, index copies and bounded index queries return their specified natural values.
  arithmetic: standard
  program: stored-scalar
---

First-maximum active-column pivoting with exact and rounded guarantees.

::: implementation
schema: implementation/v1
id: plu-standard-factorization
label: Main theorem
title: Partial pivoting guarantee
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

    The row log $H_k$ records the selected **current-position** row at step $k$, with $k\le H_k<N$. It is a swap history, not the final permutation vector. Write $P=\texttt{luPivotPermutation}(H,N)$ for its composition. The permuted original matrix is $\mathbf{B}=\mathbf{A}.\texttt{submatrix}(P,\mathrm{id})$, meaning $\mathbf{B}_{ij}=\mathbf{A}_{P(i),j}$.

    `select_pivot` scans rows $k,\ldots,N-1$ of column $k$ and returns the first row of maximum absolute value, paired with column $k$. Strict improvements replace the incumbent; ties retain the earliest row.

    ```text
    if N > 0:
        R = copy(A); L = zeros(N,N); U = zeros(N,N)
        for k = 0,...,N-1:
            (r,c) = select_pivot(R,k)
            swap rows k,r of R and L
            swap columns k,k of R and U
            H[k] = r       # internal column-history word is reused
            scalar_step(k)
    return L,U,H
    ```

    Row-only policies fix `c=k`, report only `H`, and reuse one internal column-history word instead of allocating a hidden length-$N$ log. All four matching exchanges are scalar copies, including equal-index exchanges. `scalar_step(k)` first writes `L[k,k] = 1`, divides the residual column tail by `R[k,k]` into `L[k+1:N,k]`, and copies `R[k,k:N]` into the upper row. A zero pivot writes zero lower-tail literals and skips division. For a nonzero pivot it then saves the **whole** pivot column `c` and row `r`, forms `a = (-1)/R[k,k]`, and updates the **whole** residual, column by column:

    ```text
    for j = 0,...,N-1:
        t = a * r[j]
        for i = 0,...,N-1:
            R[i,j] = R[i,j] + t * c[i]
    ```

    At a zero pivot this residual update is skipped. The saved operands and the displayed multiplication order matter in the rounded model. This is the actual scalar tree, including retired rows and columns.
  algorithm_sources:
  - decl:NLAlib.LU.factorPartial
  - decl:NLAlib.LU.partialChoice
  - decl:NLAlib.LU.factorRowPivoted
  - decl:NLAlib.LU.pivotedStep
  - decl:NLAlib.LU.step
work:
  cost: |-
    The actual program's instruction polynomial evaluates to
    $$W(N)=22N^3+323N^2+598N+112.$$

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
    count: $\leq 4N^2+3N+7$ cells
    details: This is the format used by the existing real-word certificate. The count includes blank output capacity
      and is not a claim that an arbitrary real occupies one native byte.
    parts:
    - name: Supplied source and output capacities
      count: $3N^2+N$ cells
    - name: Additional scoped scratch
      count: $\leq N^2+2N+7$ cells
  memory_notes: The source, buffer extents and tape position are preserved by the declared output frame; scoped scratch
    is released. A concrete scalar byte width has not been chosen for this abstract certificate. Native integer-pivot
    launch formats and their checked byte budgets are presented separately below.
evidence:
  cost_sources:
  - decl:NLAlib.LU.PartialCertification.eval_countPoly_program
  - decl:NLAlib.LU.PartialCertification.staticPeak_program_le
result:
  assumptions: Supply the original input, admissible dimensions, live buffers, blank output capacities and the separation
    required by the declared routine interface. The selected arithmetic model supplies the additional hypotheses below.
    Let $P$ be the permutation obtained by replaying the actual row swap history $H$ in order. Write $\mathbf{B}_{ij}=\mathbf{A}_{P(i),j}$.
models:
  exact:
    contract:
      certified_model:
        profile: scalar-index-exact
        algorithm: NLAlib.LU.PartialCertification.algorithm
    result:
      assumptions: Scalar operations satisfy `ExactModel`; comparisons agree with decoded real values. Pivoted routines
        also require exact stored-index literals, bounded stored-index queries and any index copies used by the selected
        tree (`IsIndexLit`, `IsToNat`, `IsIndexCopy`). The boxed certificates instantiate the scalar/index profile over
        real words with exact arithmetic.
      accuracy: For every original real matrix, the actual logs determine $\mathbf{B}$ as above. The returned factors
        are its canonical lower and upper factors, satisfy $\mathbf{B}=\mathbf{L}\mathbf{U}$, and obey $|\mathbf{L}_{ij}|\le1$.
        The lower factor is unit triangular. Singular and empty matrices are included; a zero selected pivot has zero
        active column and skips unsafe division.
      finite_execution:
        source: decl:NLAlib.LU.PartialCertification.algorithm_checked
        statement: Suppose `Inputs.checkSize` accepts the dimensions, the initial words are legal, the backend satisfies
          `FinitePrimitives`, and the payload and instruction limits cover the specification. The bounded execution succeeds
          with the stated output. Index and address accesses are safe. Memory and instruction usage stay within both
          the specification and the machine limits.
      sources:
      - decl:NLAlib.LU.factorPartial_meets
      - decl:NLAlib.Ops.Algorithm.finiteOutcome
      - decl:NLAlib.Ops.Specification.FiniteOutcome.machineBounds
  standard:
    contract:
      model_note: The routine theorem specializes to [relative real scalar arithmetic with indices](/explore/operation-models/scalar-index/#scalar-index-relative).
        It additionally requires exact dimension literals through the stated bound.
    result:
      assumptions: The same scalar instruction tree is interpreted by `StdModel u dec M`, with $u\ge0$, exact decoded
        comparisons, exact stored-index queries, index copies and index literals, and exact natural literals through
        `literalBound`, with $N\le\texttt{literalBound}$. The standard relative-error laws assume arithmetic stays within
        their range; this is not a universal guarantee for native IEEE or `Float` execution.
      accuracy: |-
        Every original matrix is admitted, including singular and empty matrices, when $N\le\texttt{literalBound}$ and the stated scalar/index laws hold. The actual logs determine $\mathbf{B}$, the permuted original matrix. The actual factors are unit lower and upper triangular, and $|\mathbf{L}_{ij}|\le1+u$ for every $u\ge0$. If additionally $u<1$, then
        $$|(\mathbf{B}-\mathbf{L}\mathbf{U})_{ij}|\le\gamma_{N+4}\sum_k |\mathbf{L}_{ik}|\,|\mathbf{U}_{kj}|,$$
        where $\gamma_{N+4}=\texttt{Computation.roundingFactor}(N+4,u)=(1-u)^{-(N+4)}-1$.
        No nonsingularity, nonzero computed-pivot, or successful-run premise is assumed.
        This is a `Routine.Meets` accuracy theorem for the actual program. The boxed `Algorithm` certificate above is the exact-model certificate; the rounded result does not construct a separate boxed certificate.
      sources:
      - decl:NLAlib.LU.Rounded.factorPartial_meets
::: end-implementation

## @definitions

{{ generated:implementation-source }}

## @variant Typed integer-pivot launch

::: implementation
schema: implementation/v1
id: plu-standard-integer-launch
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
    Run the same displayed factorization tree through `NLAlib.LU.IntegerPivots.factor` with the `partialPivot` policy.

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
evidence:
  cost_sources:
  - decl:NLAlib.Ops.IntegerMemory.indexFormat
result:
  sources:
  - decl:NLAlib.Ops.TypedMemory.checked_of_run
  - decl:NLAlib.Ops.Program.execution_of_execBounded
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
      - decl:NLAlib.LU.IntegerPivots.history_of_factor
  standard:
    result:
      assumptions: Assume the native partial-pivot call returned `.ok out`, with the source/readability and output-capacity
        hypotheses of `partial_rounded`. Require $u\ge0$, a real reference machine satisfying `StdModel u`, agreement
        of each successful used scalar opcode with that reference under the scalar decoder, and exact decoded comparisons.
        The source uses no index-to-scalar cast. **No relation between unsigned width and scalar significand is required.**
      accuracy: |-
        The actual unsigned partners determine the row permutation $P$, and the decoded factors are unit lower and upper triangular with $|\widehat{\mathbf{L}}_{ij}|\le1+u$. Write $\mathbf{B}_{ij}=\mathbf{A}_{P(i),j}$. If $u<1$,

        $$|(\mathbf{B}-\widehat{\mathbf{L}}\widehat{\mathbf{U}})_{ij}|\le\gamma_{N+4}\sum_k|\widehat{\mathbf{L}}_{ik}|\,|\widehat{\mathbf{U}}_{kj}|,\qquad\gamma_{N+4}=(1-u)^{-(N+4)}-1.$$

        The numerical conclusions concern this accepted run. The theorem assumes its `.ok` result; it is not a no-overflow or total-admission theorem for the concrete scalar backend.
      sources:
      - decl:NLAlib.LU.IntegerPivots.partial_rounded
      - decl:NLAlib.LU.IntegerPivots.partial_arithmetic_covers
::: end-implementation

## @resources

Work and sequential span count full unit-cost structural instructions: scalar operations, comparisons, index queries, addressing, loops, calls, and allocation. Storage is in abstract unit-width cells. Caller storage includes the original matrix and blank output capacities; scratch is additional. These are bounds on the actual Ops tree, including order zero, rather than floating-point operation counts or elapsed-time estimates.


::: theorem decl:NLAlib.LU.PartialCertification.eval_countPoly_program name="Instruction work and span"
The actual program's instruction polynomial evaluates to
$$W(N)=22N^3+323N^2+598N+112.$$
:::

::: theorem decl:NLAlib.LU.PartialCertification.staticPeak_program_le name="Additional scratch"
Additional scratch is at most $N^2+2N+7$ cells. The caller supplies $3N^2+N$ resident cells, including all blank outputs.
:::

::: theorem decl:NLAlib.LU.PartialCertification.algorithm_checked name="Exact stored-program certificate"
Under exact arithmetic, the concrete boxed `Algorithm` checks its specification, work, confinement, and additional-space bounds on its declared original-input domain. This certificate accounts for the actual program and its input/output capacities.
:::

## @results

### Exact arithmetic

::: theorem decl:NLAlib.LU.factorPartial_meets name="Exact factors from actual pivot history"
For every original real matrix, the actual logs determine $B$ as above. The returned factors are its canonical lower and upper factors, satisfy $\mathbf{B}=\mathbf{L}\mathbf{U}$, and obey $|\mathbf{L}_{ij}|\le1$. The lower factor is unit triangular. Singular and empty matrices are included; a zero selected pivot has zero active column and skips unsafe division.
:::

### Standard rounding

::: theorem decl:NLAlib.LU.Rounded.factorPartial_meets name="Rounded stored factors and backward error"
Every original matrix is admitted, including singular and empty matrices, when $N\le\texttt{literalBound}$ and the stated scalar/index laws hold. The actual logs determine $B$, the permuted original matrix. The actual factors are unit lower and upper triangular, and $|\mathbf{L}_{ij}|\le1+u$ for every $u\ge0$. If additionally $u<1$, then
$$|(\mathbf{B}-\mathbf{L}\mathbf{U})_{ij}|\le\gamma_{N+4}\sum_k |\mathbf{L}_{ik}|\,|\mathbf{U}_{kj}|,$$
where $\gamma_{N+4}=\texttt{Computation.roundingFactor}(N+4,u)=(1-u)^{-(N+4)}-1$.
No nonsingularity, nonzero computed-pivot, or successful-run premise is assumed.
:::

This is a `Routine.Meets` accuracy theorem for the actual program. The boxed `Algorithm` certificate above is the exact-model certificate; the rounded result does not construct a separate boxed certificate.

## @coverage

The standard model shown here requires its stated scalar and exact-index laws. A universal native IEEE execution or native throughput guarantee is not presented.

## @background

{{ generated:mathematical-method }}
