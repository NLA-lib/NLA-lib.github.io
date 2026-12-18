---
uid: 74c42058-e4d0-5e22-aff0-6491e632cf53
kind: implementation
id: rook-pivoting
algorithm: pluq
title: Rook pivoting
summary: Bounded alternating column and row scans with independent pivot logs.
status: ready
sections_collapsed: true
implementation_declarations:
- NLAlib.LU.factorRook
- NLAlib.LU.rookChoice
- NLAlib.LU.rookInitialize
- NLAlib.LU.rookSearch
- NLAlib.LU.rookAdvance
arithmetic_models:
- id: exact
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

Bounded alternating column and row scans with independent pivot logs.

::: implementation
schema: implementation/v1
id: pluq-rook-pivoting-factorization
label: Main theorem
title: Rook pivoting guarantee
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
  - name: $Q_{\mathrm{log}}$
    type: Length-$N$ independent column swap history
  algorithm: |-
    The input is an $N\times N$ real matrix in column-major storage, with entry $(i,j)$ at offset $jN+i$. The source is read only. The caller supplies separate blank $N^2$-cell lower and upper output buffers; all residual and temporary buffers are scoped scratch. The routine copies the source before zero-filling the factors. Buffer capacity, liveness, and separation are part of the stored-execution contract.

    The row log $H_k$ records the selected **current-position** row at step $k$, with $k\le H_k<N$. It is a swap history, not the final permutation vector. Write $P=\texttt{luPivotPermutation}(H,N)$ for its composition. The column log $Q_k$ independently records the current-position column selected at step $k$, with $k\le Q_k<N$. Let $C=\texttt{luPivotPermutation}(Q,N)$; the precise convention is $\mathbf{B}=\mathbf{A}.\texttt{submatrix}(P,C)$, so $\mathbf{B}_{ij}=\mathbf{A}_{P(i),C(j)}$.

    `select_pivot` executes this bounded stored search. Each column/row scan keeps its first maximum:

    ```text
    c = k
    (r,best) = first_abs_column_max(R,k,c)
    (candidate,rowMaximum) = first_abs_row_max(R,k,r)
    for at most N-k-1 continuations, while best < rowMaximum:
        c = candidate
        (r,best) = first_abs_column_max(R,k,c)
        (candidate,rowMaximum) = first_abs_row_max(R,k,r)
    return r,c
    ```

    Only a strict improvement continues, so equality retains the incumbent column. The LU driver uses the counted `rookLoop.bounded` realization; `rookSearch_control_returns` also proves the uncapped control loop returns the same result, within the certified number of advances and one final guard test. The proved finite active-column progress makes this cap sufficient: the returned entry is maximal in both its active row and column. There is no assumed search-convergence or successful-run premise.

    ```text
    if N > 0:
        R = copy(A); L = zeros(N,N); U = zeros(N,N)
        for k = 0,...,N-1:
            (r,c) = select_pivot(R,k)
            swap rows k,r of R and L
            swap columns k,c of R and U
            H[k] = r; Q[k] = c
            scalar_step(k)
    return L,U,H,Q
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
  - decl:NLAlib.LU.factorRook
  - decl:NLAlib.LU.rookChoice
  - decl:NLAlib.LU.rookInitialize
  - decl:NLAlib.LU.rookSearch
  - decl:NLAlib.LU.rookAdvance
work:
  cost: |-
    The actual program's instruction polynomial evaluates to
    $$W(N)=142N^3+727N^2+876N+109.$$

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
    count: $\leq 4N^2+4N+7$ cells
    details: This is the format used by the existing real-word certificate. The count includes blank output capacity
      and is not a claim that an arbitrary real occupies one native byte.
    parts:
    - name: Supplied source and output capacities
      count: $3N^2+2N$ cells
    - name: Additional scoped scratch
      count: $\leq N^2+2N+7$ cells
  memory_notes: The source, buffer extents and tape position are preserved by the declared output frame; scoped scratch
    is released. A concrete scalar byte width has not been chosen for this abstract certificate. Native integer-pivot
    launch formats and their checked byte budgets are presented separately below.
result:
  assumptions: Supply the original input, admissible dimensions, live buffers, blank output capacities and the separation
    required by the declared routine interface. The selected arithmetic model supplies the additional hypotheses below.
    Let $P$ be the permutation obtained by replaying the actual row swap history $H$ in order. Let $C$ similarly replay
    the column history; write $\mathbf{B}_{ij}=\mathbf{A}_{P(i),C(j)}$.
  sources:
  - decl:NLAlib.LU.RookCertification.eval_countPoly_program
  - decl:NLAlib.LU.RookCertification.staticPeak_program_le
models:
  exact:
    contract:
      certified_model:
        profile: scalar-index-exact
        algorithm: NLAlib.LU.RookCertification.algorithm
    result:
      assumptions: |-
        Scalar operations satisfy `ExactModel`; comparisons agree with decoded real values. Pivoted routines also require exact stored-index literals, bounded stored-index queries and any index copies used by the selected tree (`IsIndexLit`, `IsToNat`, `IsIndexCopy`). The boxed certificates instantiate the scalar/index profile over real words with exact arithmetic.

        For the finite-execution part of the boxed certificate, also require successful `Inputs.checkSize` admission, legal initial words, the backend's `FinitePrimitives` contracts, and payload/instruction caps covering the published specification. These are admission and primitive hypotheses; a successful run is a conclusion.
      accuracy: |-
        For every original real matrix, the actual logs determine $\mathbf{B}$ as above. The returned factors are its canonical lower and upper factors, satisfy $\mathbf{B}=\mathbf{L}\mathbf{U}$, and obey $|\mathbf{L}_{ij}|\le1$. The lower factor is unit triangular. Singular and empty matrices are included; a zero selected pivot has zero active column and skips unsafe division.

        At those admitted finite sizes, `algorithm_checked` also supplies an actual successful bounded execution. Its output obeys the same numerical specification, all reached index/address accesses are safe, and its observed memory and instruction log obey both the specification and the selected machine caps.
      sources:
      - decl:NLAlib.LU.factorRook_meets
      - decl:NLAlib.LU.RookCertification.algorithm_checked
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
      - decl:NLAlib.LU.Rounded.factorRook_meets
      - decl:NLAlib.LU.rookSearch_control_returns
::: end-implementation

## Lean implementation

{{ generated:implementation-source }}

## Typed integer-pivot launch

::: implementation
schema: implementation/v1
id: pluq-rook-pivoting-integer-launch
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
  - name: $Q_{\mathrm{log}}$
    type: Exact unsigned column-swap partners
  algorithm: |-
    Run the same displayed factorization tree through `NLAlib.LU.IntegerPivots.factor` with the `rook` policy.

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
    count: $2N$ supplied elements
    details: '`IntegerMemory.indexFormat w` stores exact unsigned integers below $2^w$. Its width is $b_w=\max(1,\lceil
      w/8\rceil)$ payload bytes per element; it is independent of the scalar significand.'
    parts:
    - name: Row swap history
      count: $N$ elements
    - name: Column swap history
      count: $N$ elements
  memory_notes: |-
    With exactly the displayed caller capacities, $B_0=3N^2s+2Nb_w$ bytes. Larger resident buffers are charged at their full declared lengths. Here $S_{\mathrm{bytes}}=\mathtt{out.peak}$ is the observed peak additional payload, including scratch in its resolved formats and declared primitive workspace. The earlier abstract scratch-cell bound is not a proved per-format byte partition for this typed launcher. Payload accounting excludes host object headers and runtime/container overhead. These are declared-format payloads; the generic scalar profile does not supply a concrete scalar encoding.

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


::: theorem decl:NLAlib.LU.RookCertification.eval_countPoly_program name="Instruction work and span"
The actual program's instruction polynomial evaluates to
$$W(N)=142N^3+727N^2+876N+109.$$
:::

::: theorem decl:NLAlib.LU.RookCertification.staticPeak_program_le name="Additional scratch"
Additional scratch is at most $N^2+2N+7$ cells. The caller supplies $3N^2+2N$ resident cells, including all blank outputs.
:::

::: theorem decl:NLAlib.LU.RookCertification.algorithm_checked name="Exact stored-program certificate"
Under exact arithmetic, the concrete boxed `Algorithm` checks its specification, work, confinement, and additional-space bounds on its declared original-input domain. This certificate accounts for the actual program and its input/output capacities.
:::

## Accuracy

### Exact arithmetic

::: theorem decl:NLAlib.LU.factorRook_meets name="Exact factors from actual pivot history"
For every original real matrix, the actual logs determine $B$ as above. The returned factors are its canonical lower and upper factors, satisfy $B=LU$, and obey $|L_{ij}|\le1$. The lower factor is unit triangular. Singular and empty matrices are included; a zero selected pivot has zero active column and skips unsafe division.
:::

### Standard rounding

::: theorem decl:NLAlib.LU.Rounded.factorRook_meets name="Rounded stored factors and backward error"
Every original matrix is admitted, including singular and empty matrices, when $N\le\texttt{literalBound}$ and the stated scalar/index laws hold. The actual logs determine $B$, the permuted original matrix. The actual factors are unit lower and upper triangular, and $|L_{ij}|\le1+u$ for every $u\ge0$. If additionally $u<1$, then
$$|(B-LU)_{ij}|\le\gamma_{N+4}\sum_k |L_{ik}|\,|U_{kj}|,$$
where $\gamma_{N+4}=\texttt{Computation.roundingFactor}(N+4,u)=(1-u)^{-(N+4)}-1$.
No nonsingularity, nonzero computed-pivot, or successful-run premise is assumed.
:::

This is a `Routine.Meets` accuracy theorem for the actual program. The boxed `Algorithm` certificate above is the exact-model certificate; the rounded result does not construct a separate boxed certificate.

::: theorem decl:NLAlib.LU.eval_factorRook_zero name="Empty execution"
At $N=0$ the actual outer guard returns the original memory without reading handles, allocating scratch, entering a frame, or requiring an arithmetic model.
:::

## Not yet presented

The typed unsigned-history transfer displayed here is exact-model only. The standard-rounding theorem concerns the abstract index-word interpretation; a rounded native-integer transfer is currently proved for partial LU, not for this policy.

The standard model shown here requires its stated scalar and exact-index laws. A universal native IEEE execution or native throughput guarantee is not presented.


## Mathematical method

{{ generated:mathematical-method }}
