---
kind: implementation
id: diagonal-pivoting
algorithm: pivoted-cholesky
title: First-maximum diagonal pivoting
summary: Scan the residual diagonal, exchange both residual coordinates and factor rows, then run a zero-safe Cholesky step.
status: ready
sections_collapsed: true
arithmetic_models:
- id: exact
  analyses: [pivoted-cholesky/bounds]
  guarantees: >-
    Scalar arithmetic is exact after decoding, and comparisons agree with the decoded ordering. Stored index literals, index copies and bounded index queries return their specified natural values.
  arithmetic: exact
  program: stored-scalar
implementation_declarations:
- NLAlib.Cholesky.pivotedRightLooking
- NLAlib.Cholesky.pivotedStep
- NLAlib.Cholesky.diagonalChoice
- NLAlib.Cholesky.pivotedAdvance
- NLAlib.Cholesky.rightStepTotal
---

Scan the residual diagonal, exchange both residual coordinates and factor rows, then run a zero-safe Cholesky step.

::: implementation
schema: implementation/v1
id: pivoted-cholesky-diagonal-pivoting-factorization
label: Main theorem
title: First-maximum diagonal pivoting guarantee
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
  - name: $H$
    type: Length-$N$ row swap history
    details: Entry $H_k$ is a zero-based absolute current-position partner, not the final permutation. The abstract certificate
      uses exact decoded index words; the separate typed launch below uses unsigned storage.
  algorithm: |-
    `NLAlib.Cholesky.pivotedRightLooking` reads a real $N\times N$ PSD matrix $\mathbf A$ and writes a square lower factor $\mathbf L$ plus an $N$-word pivot log $H$. Matrix buffers are column-major: $(i,j)$ is at $jN+i$. The log stores absolute **current-position** indices, not a final permutation vector.

    ```text
    if N > 0:
        allocate R[N*N]; copy A to R; fill L with literal zeros
        for k = 0,...,N-1:
            gather diagonal R[k,k],...,R[N-1,N-1]
            scan for its first maximum absolute value
            read selected absolute index r through a bounded stored-index query
            swap rows k,r and columns k,r of R
            swap the full rows k,r of L
            store the dimension literal r in H[k]
            if R[k,k] == 0:
                fill L[k:N,k] with literal zeros
            else:
                t = sqrt(R[k,k])
                copy R[k+1:N,k] to L[k+1:N,k]
                divide copied words by t; L[k,k] = t
                save c = R[:,k] and s = R[k,:]
                a = literal(-1) / R[k,k]
                for j = 0,...,N-1:
                    b = a * s[j]
                    for i = 0,...,N-1:
                        v = b * c[i]
                        R[i,j] = R[i,j] + v
        release scoped scratch
    ```

    PSD residual diagonals are nonnegative, so maximum absolute diagonal agrees with maximum diagonal. Ties select the first available index. Every step runs, including zero-pivot steps; there is no tolerance or early rank truncation. A zero pivot performs no division. At $N=0$ the raw body reads no operands, allocates nothing and leaves memory unchanged.
  algorithm_sources:
  - decl:NLAlib.Cholesky.pivotedRightLooking
  - decl:NLAlib.Cholesky.pivotedStep
  - decl:NLAlib.Cholesky.diagonalChoice
  - decl:NLAlib.Cholesky.pivotedAdvance
  - decl:NLAlib.Cholesky.rightStepTotal
work:
  cost: |-
    The evaluated tree polynomial is
    $$W(N)=22N^3+283N^2+504N+60.$$
    It bounds work and sequential span in the scalar/index model, including actual diagonal scans, index reads, symmetric exchanges, arithmetic and structural instructions.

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
    count: $\leq 3N^2+3N+4$ cells
    details: This is the format used by the existing real-word certificate. The count includes blank output capacity
      and is not a claim that an arbitrary real occupies one native byte.
    parts:
    - name: Supplied source and output capacities
      count: $2N^2+N$ cells
    - name: Additional scoped scratch
      count: $\leq N^2+2N+4$ cells
  memory_notes: The source, buffer extents and tape position are preserved by the declared output frame; scoped scratch
    is released. A concrete scalar byte width has not been chosen for this abstract certificate. Native integer-pivot
    launch formats and their checked byte budgets are presented separately below.
result:
  assumptions: Supply the original input, admissible dimensions, live buffers, blank output capacities and the separation
    required by the declared routine interface. The selected arithmetic model supplies the additional hypotheses below.
  sources:
  - decl:NLAlib.Cholesky.PivotedCertification.eval_countPoly_program
  - decl:NLAlib.Cholesky.PivotedCertification.staticPeak_program_le
models:
  exact:
    contract:
      certified_model:
        profile: scalar-index-exact
        algorithm: NLAlib.Cholesky.PivotedCertification.algorithm
    result:
      assumptions: |-
        Exact decoded scalar arithmetic (`ExactModel` and `IsScalar`) is combined with exact comparison, dimension-literal and bounded stored-index contracts. The declared domain is the original PSD input, including singular matrices and the zero matrix. Factor and log output buffers are separate; the declared interface preserves the source.

        For the finite-execution part of the boxed certificate, also require successful `Inputs.checkSize` admission, legal initial words, the backend's `FinitePrimitives` contracts, and payload/instruction caps covering the published specification. These are admission and primitive hypotheses; a successful run is a conclusion.
      accuracy: |-
        Every admitted PSD input is factored successfully under the local exact contracts. The actual log gives $p_k\in\{k,\ldots,N-1\}$, the first maximal current residual diagonal at step $k$. Starting with the identity ordering, successively exchange positions $k,p_k$; write the final ordering as $\sigma$. The actual output is the canonical Cholesky factor of $\mathbf B$, where $B_{ij}=A_{\sigma(i),\sigma(j)}$. Equivalently, for $\mathbf{P}_{i,\sigma(i)}=1$,
        $$\mathbf P\mathbf A\mathbf P^{\mathsf T}=\mathbf L\mathbf L^{\mathsf T}.$$
        The factor is lower triangular with nonnegative diagonal and literal upper zeros. Source and buffer extents are retained, tape position is restored and scratch is released. No computed-pivot or successful-run premise is assumed.

        At those admitted finite sizes, `algorithm_checked` also supplies an actual successful bounded execution. Its output obeys the same numerical specification, all reached index/address accesses are safe, and its observed memory and instruction log obey both the specification and the selected machine caps.
      sources:
      - decl:NLAlib.Cholesky.PivotedCertification.algorithm_checked
      - decl:NLAlib.Ops.Algorithm.finiteOutcome
      - decl:NLAlib.Ops.Specification.FiniteOutcome.machineBounds
::: end-implementation

## @definitions

{{ generated:implementation-source }}

## @variant Typed integer-pivot launch

::: implementation
schema: implementation/v1
id: pivoted-cholesky-diagonal-pivoting-integer-launch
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
  - name: $H$
    type: Exact unsigned row-swap partners
  algorithm: |-
    Run the same displayed factorization tree through `NLAlib.Cholesky.IntegerPivots.factor`.

    `ScalarInteger.Profile.run` resolves scratch formats from their operand uses, validates buffer tags, and executes through `TypedMemory.run` and `Program.execBounded`. Index literals and index copies target unsigned cells; numerical arithmetic targets scalar cells.
  algorithm_sources:
  - decl:NLAlib.Cholesky.IntegerPivots.factor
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
    count: $2N^2$ supplied elements
    details: Each scalar element has $s=\mathtt{P.scalar.bytes}$ payload bytes. This format is chosen by the backend;
      it is not automatically binary64.
    parts:
    - name: Original matrix and factor buffers
      count: $2N^2$ elements
  - name: Unsigned index format
    count: $N$ supplied elements
    details: '`IntegerMemory.indexFormat w` stores exact unsigned integers below $2^w$. Its width is $b_w=\max(1,\lceil
      w/8\rceil)$ payload bytes per element; it is independent of the scalar significand.'
    parts:
    - name: Row swap history
      count: $N$ elements
  memory_notes: |-
    With exactly the displayed caller capacities, $B_0=2N^2s+Nb_w$ bytes. Larger resident buffers are charged at their full declared lengths. Here $S_{\mathrm{bytes}}=\mathtt{out.peak}$ is the observed peak additional payload, including scratch in its resolved formats and declared primitive workspace. The earlier abstract scratch-cell bound is not a proved per-format byte partition for this typed launcher. Payload accounting excludes host object headers and runtime/container overhead. These are declared-format payloads; the generic scalar profile does not supply a concrete scalar encoding.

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

        Scalar operations must implement the exact reference machine (`ExactModel` and operation equality), and comparisons must agree with decoded values. The original decoded matrix is positive semidefinite.
      accuracy: For a PSD input, the decoded output factor and the actual unsigned history satisfy the diagonal-pivot,
        canonical-factor and permuted Gram identities stated above. This is conditional numerical correctness of the
        accepted typed launch; it does not prove that every PSD input passes arbitrary finite limits.
      sources:
      - decl:NLAlib.Cholesky.IntegerPivots.factor_post
::: end-implementation

## @resources

::: theorem decl:NLAlib.Cholesky.PivotedCertification.eval_countPoly_program name="Pivoted scalar instruction work"
The evaluated tree polynomial is
$$W(N)=22N^3+283N^2+504N+60.$$
It bounds work and sequential span in the scalar/index model, including actual diagonal scans, index reads, symmetric exchanges, arithmetic and structural instructions.
:::

::: theorem decl:NLAlib.Cholesky.PivotedCertification.staticPeak_program_le name="Scratch and caller capacity"
Additional scratch is at most $N^2+2N+4$ scalar cells. Caller source, blank factor and blank pivot log add $2N^2+N$, giving total resident allowance $3N^2+3N+4$. Scratch is scoped; these are abstract cell bounds rather than bytes or hardware performance estimates.
:::

## @results

::: theorem decl:NLAlib.Cholesky.PivotedCertification.algorithm_checked name="Exact PSD factor and actual pivot log"
Every admitted PSD input is factored successfully under the local exact contracts. The actual log gives $p_k\in\{k,\ldots,N-1\}$, the first maximal current residual diagonal at step $k$. Starting with the identity ordering, successively exchange positions $k,p_k$; write the final ordering as $\sigma$. The actual output is the canonical Cholesky factor of $\mathbf B$, where $B_{ij}=A_{\sigma(i),\sigma(j)}$. Equivalently, for $P_{i,\sigma(i)}=1$,
$$\mathbf P\mathbf A\mathbf P^{\mathsf T}=\mathbf L\mathbf L^{\mathsf T}.$$
The factor is lower triangular with nonnegative diagonal and literal upper zeros. Source and buffer extents are retained, tape position is restored and scratch is released. No computed-pivot or successful-run premise is assumed.
:::

## @coverage

This full exact factorization certificate does not supply a tolerance-driven low-rank stopping rule or a rounded execution guarantee.

## @background

{{ generated:mathematical-method }}
