---
kind: implementation
id: with-accumulator
algorithm: hessenberg-reduction
title: Bottom-up reduction with stored accumulator
summary: Reduce a complex matrix and replay the rotation log on a separate stored accumulator, with a tracked unitary-similarity contract.
status: ready
sections_collapsed: true
implementation_declarations:
- NLAlib.hessenbergReduceQ
- NLAlib.hessenbergReduceLast
- NLAlib.givensReplayColumns
arithmetic_models:
- id: standard
  guarantees: >-
    Scalar results satisfy $|\widehat t-t|\le u|t|$ with unit roundoff $u$. Comparisons, conversion to an admitted index and natural literals through the supplied bound are exact.
  arithmetic: standard
  program: stored-scalar
---

::: implementation
schema: implementation/v1
id: accumulated-reduction
label: Main theorem
title: Hessenberg reduction with a stored change of basis
procedure:
  input:
  - name: $\mathbf{A}$
    type: Stored complex $N\times N$ matrix
  - name: $\mathbf{U}$
    type: Arbitrary initial complex $N\times N$ accumulator in a disjoint buffer
  output:
  - name: $\widehat{\mathbf{H}}$
    type: Hessenberg matrix in the overwritten matrix buffer
  - name: $\widehat{\mathbf{U}}$
    type: Updated accumulator in its original buffer
  algorithm: |-
    ```text
    allocate Lg[N * (1 + 5*(N-1))]
    open Lg as N slots, each of width N-1
    run bottom-up reduction of A, recording into Lg from slot zero
    replay the closed log on columns of U
    release Lg
    return A,U
    ```
  algorithm_sources:
  - decl:NLAlib.hessenbergReduceQ
  - decl:NLAlib.givensReplayColumns
work:
  operations:
  - name: Rotation log and reduction
    count: 1 reduction
    guarantee: Open the log, apply adjacent rotations and record their generating pairs.
  - name: Accumulator replay
    count: 1 replay
    guarantee: The log has $N(N-1)$ positions, including unused identity entries.
models:
  standard:
    contract:
      model_note: The scalar and index operations fit [relative real scalar arithmetic with indices](/explore/operation-models/scalar-index/#scalar-index-relative).
        The numerical result also needs exact literals through its stated dimension bound.
    work:
      cost: At positive order and zero offsets the instrumented reducer has a unit-instruction upper bound of $2998N^3$.
    space:
      storage:
      - name: Real words
        count: $4N^2$ supplied
        details: The scoped log adds $N(1+5(N-1))$ words plus nested reduction and replay scratch.
    evidence:
      cost_sources:
      - decl:NLAlib.Schur.size_stmtCost_hessenbergReduceQ_le
    result:
      assumptions: Use standard rounding, exact comparisons and index conversion, bounded literals and valid separated
        blocks. Let $N\le n_{\max}$ with $200n_{\max}^2u\le1$.
      accuracy: For an exact unitary $\mathbf{V}$, $\widehat{\mathbf{H}}=\mathbf{V}^{\mathsf H}(\mathbf{A}+\mathbf{E})\mathbf{V}$,
        $\|\mathbf{E}\|_2\le50n_{\max}^2u\|\mathbf{A}\|_2$, and $\|\widehat{\mathbf{U}}-\mathbf{U}\mathbf{V}\|_2\le27n_{\max}^2u\|\mathbf{U}\|_2$.
        Termination holds on every tape.
      sources:
      - decl:NLAlib.hessenbergReduceQ_hessenbergReducerContract
::: end-implementation

## @background

{{ generated:mathematical-method }}

## @procedure

The tree `hessenbergReduceQ` takes `[N] (A,U) → (A,U)`, with separate live complex $N\times N$ matrix and accumulator blocks. Both use interleaved real and imaginary words in column-major order. The accumulator is an arbitrary supplied matrix; initializing it to the identity is the caller's responsibility when transformation vectors are wanted.

Natural subtraction is truncated at zero. The [bottom-up program](/explore/algorithms/hessenberg-reduction/implementations/bottom-up/) records and validates its rotations; unused slots and entries represent identity rotations. Replay recomputes rounded coefficients from the logged pairs and applies the corresponding right adjoint rotations to the accumulator. It does not copy an exactly unitary matrix into storage.

{{ generated:implementation-source }}

## @contract

{{ generated:arithmetic-model-selector }}

Assume scalar operations satisfy `StdModel u id M`, with exact comparisons and conversion to natural indices (`IsCmp id`, `IsToNat id`), index literals, and exact natural literals up to $n_{\max}\ge1$. The reviewed contract applies at orders $N\le n_{\max}$ when $200n_{\max}^2u\le1$. The two matrix blocks must be live, valid and spatially disjoint. Standard relative rounding excludes overflow and underflow; no finite exponent range is asserted.

## @resources

The caller supplies two $2N^2$-word matrix blocks. The wrapper allocates $N(1+5(N-1))$ scoped log words in addition to the reduction and replay's nested scratch. It runs one log opening, one bottom-up reduction, and one replay. The replay contract bounds error using the fixed log capacity of $N(N-1)$ entry positions, including zero-filled identities; this is distinct from the number of active rotations. At positive order with zero offsets, the unit-cost instruction count is at most $2998N^3$ (see the main theorem). The log allocation alone does not bound total peak memory.

## @results

::: theorem decl:NLAlib.hessenbergReduceQ_hessenbergReducerContract name="Stored Hessenberg reducer with tracked accumulator"
Under the model, size, capacity and separation hypotheses above, the tree satisfies the dense Schur pipeline's `HessenbergReducerContract`. It terminates on every tape and stores an upper Hessenberg matrix $\widehat{\mathbf{H}}$ and accumulator $\widehat{\mathbf{U}}$. There is an exact unitary $\mathbf{V}$ and a perturbation $\mathbf{E}$ such that
$$\widehat{\mathbf{H}}=\mathbf{V}^{\mathsf{H}}(\mathbf{A}+\mathbf{E})\mathbf{V},\qquad
\|\mathbf{E}\|_2\le50n_{\max}^2u\|\mathbf{A}\|_2,$$
and
$$\|\widehat{\mathbf{U}}-\mathbf{U}\mathbf{V}\|_2\le27n_{\max}^2u\|\mathbf{U}\|_2.$$
The guarantee holds for the supplied initial accumulator $\mathbf{U}$; it does not assume $\mathbf{U}=\mathbf{I}$ or assert that $\widehat{\mathbf{U}}$ is exactly unitary.
:::

## @coverage

This program is a reduction stage, not a complete Schur eigensolver. The [dense Schur pipeline](/explore/algorithms/qr-iteration/implementations/dense-schur/) composes it with later stages. The stated numerical bound assumes standard relative rounding. The workspace breakdown gives the explicit log allocation.
