---
kind: implementation
id: bottom-up
algorithm: hessenberg-reduction
title: Bottom-up scalar reduction with rotation log
summary: In-place complex Hessenberg reduction by rounded adjacent-plane similarities, with a backward-error theorem for the recorded unitary.
status: ready
sections_collapsed: true
implementation_declarations:
- NLAlib.hessenbergReduceLast
- NLAlib.reduceLastStep
- NLAlib.coefficients
- NLAlib.rotateColumns
- NLAlib.rotateRows
arithmetic_models:
- id: standard
  guarantees: >-
    Scalar results satisfy $|\widehat t-t|\le u|t|$ with unit roundoff $u$. Comparisons on decoded words and admitted index literals are exact. Natural literals are exact through the supplied bound.
  arithmetic: standard
  program: stored-scalar
---

::: implementation
schema: implementation/v1
id: logged-reduction
label: Main theorem
title: Backward stability of the logged Hessenberg reduction
procedure:
  input:
  - name: $\mathbf{A}$
    type: Stored complex $N\times N$ matrix
  - name: Rotation log
    type: Disjoint live buffer with the declared slot and entry capacities
  output:
  - name: $\widehat{\mathbf{H}}$
    type: Upper Hessenberg matrix in the original matrix buffer
  - name: Rotation log
    type: Stored pairs of coefficient inputs for the eliminations
  algorithm: |-
    Eliminate from the bottom up by adjacent right and left rotations, recording the generating pairs before applying each rotation. Finish by zeroing the strict lower subdiagonals.

    ```text
    allocate Cf[4], Uv[4]
    for i = 0,...,N-3:                         # no rounds when N < 3
        r = N-1-i
        for c = 0,...,r-2:
            p = A[r,c+1]
            q = machine_negate(A[r,c])         # negate both real words
            record (c,p,q) in slot j0+i, entry c
            Cf = rounded_givens_coefficients(p,q)
            rotate columns c,c+1 by the adjoint rotation
            rotate rows c,c+1 by the rotation
        validate slot j0+i
    write literal complex zero at every position below the subdiagonal
    release Cf,Uv
    return A,Lg
    ```
  algorithm_sources:
  - decl:NLAlib.hessenbergReduceLast
models:
  standard:
    contract:
      model_note: The scalar and index operations fit [relative real scalar arithmetic with indices](/explore/operation-models/scalar-index/#scalar-index-relative).
        The numerical result also needs exact literals through its stated dimension bound.
    work:
      cost: The log gains $N-2$ slots (truncated subtraction); each accepted rotation sweeps one complete row and column
        pair.
      operations:
      - name: Coefficient generation and rotation pair
        count: $(N-2)(N-1)/2$ for $N\ge2$
        guarantee: Loop count of the logged eliminations, excluding the final zero writes.
    space:
      storage:
      - name: Real words
        count: Matrix, log and scoped temporaries
        details: The matrix uses $2N^2$ words and each log slot uses $1+5w$ words at width $w$. The tree scopes eight
          words outside its nested kernels.
    evidence:
      cost_sources:
      - decl:NLAlib.length_hessenbergReduceLastSlots
    result:
      assumptions: Use the scalar, comparison, index and bounded-literal contracts with the initial log invariant. For
        stability take $N>0$, standard rounding with exact zero and $100N^2u\le1$.
      accuracy: The exact unitary $\mathbf{V}$ represented by the log fixes the last coordinate, and $\widehat{\mathbf{H}}=\mathbf{V}^{\mathsf
        H}(\mathbf{A}+\mathbf{E})\mathbf{V}$ with $\|\mathbf{E}\|_2\le50N^2u\|\mathbf{A}\|_2$. Word execution and termination
        also hold without the stability inequality.
      sources:
      - decl:NLAlib.hessenbergReduceLast_writes_word
      - decl:NLAlib.hessenbergReduceLast_isPerturbedUnitarySimilarBy
::: end-implementation

## @background

{{ generated:mathematical-method }}

## @procedure

The actual tree `hessenbergReduceLast` accepts `[N,w,j0] (A) → (A,Lg)`. The complex $N\times N$ matrix is stored in column-major order with real and imaginary words at offsets $2(jN+i)$ and $2(jN+i)+1$. It overwrites the matrix and appends accepted slots to an already-open slotted log, spatially disjoint from the matrix. It returns a log representation of the transformation, not a stored dense unitary matrix.

The log has `ns` slots of $1+5w$ words. Each slot has a validity word and $w$ entries containing a plane index and the real and imaginary parts of **two coefficient inputs**. The entries do not store the rounded coefficients. Unused entries are zero-filled identities. At entry the log has `j0` closed slots and an empty pending slot; require $j0+(N-2)\le\texttt{ns}$ and $w\ge N-2$, with natural subtraction truncated at zero. The program does not open the log itself.

Both rotations use explicit real scalar loops over the whole square matrix. Their order, the negation of the recorded input, and the final zero writes are part of the reduction. All planes avoid the last coordinate; the corresponding exact unitary fixes that coordinate.

{{ generated:implementation-source }}

## @contract

{{ generated:arithmetic-model-selector }}

Stored execution requires a scalar interpretation (`IsScalar`), exact comparisons (`IsCmp id`), index literals (`IsIndexLit`), and exact natural literals up to an integer $n_{\max}\ge1$, with $N\le n_{\max}+1$. The matrix and log must be live, properly stored and disjoint, with the capacities and initial log invariant stated above.

The backward-error theorem additionally assumes `StdModel u id M`, literal zero exactly zero, and $100N^2u\le1$ for positive order $N$. The standard model supplies relative scalar errors without overflow or underflow. This is not a finite-range IEEE certificate.

## @resources

There are $N-2$ accepted log slots (natural subtraction). For $N\ge2$, the listing has $(N-2)(N-1)/2$ coefficient computations and paired column/row rotations; each pair visits $N$ matrix entries in each direction. These are counts of calls visible in the loops, not a closed total Ops instruction count.

Caller storage consists of $2N^2$ matrix words and `ns` log slots of $1+5w$ words each. The outer tree scopes four coefficient words and four input-pair words. Each coefficient call scopes seven further scratch words; each row or column rotation scopes ten further words. No independently checked total peak-space bound or closed instruction certificate is asserted on this page.

::: theorem decl:NLAlib.length_hessenbergReduceLastSlots name="Number of accepted slots"
The recorded list has exactly $N-2$ slots, including the empty-round cases at orders zero, one and two.
:::

## @results

::: theorem decl:NLAlib.hessenbergReduceLast_writes_word name="Actual stored output and log"
Under the execution, literal, capacity and separation hypotheses above, the actual tree terminates, stores `hessenbergReduceLastWord M A`, and appends the accepted slots `hessenbergReduceLastSlots M A`. It writes only the matrix and log and preserves the tape position. The theorem states the operand invariants directly; this tree has no standalone `Routine.Meets` judgment.
:::

::: theorem decl:NLAlib.hessenbergReduceLast_isPerturbedUnitarySimilarBy name="Backward stability with the recorded unitary"
Let $N=n+1>0$. Under the standard model, exact literal zero and $100N^2u\le1$, the stored matrix $\widehat{\mathbf{H}}$ is exactly upper Hessenberg. The **exact unitary** $\mathbf{V}$ obtained from the recorded coefficient-input pairs fixes the last coordinate and satisfies
$$\widehat{\mathbf{H}}=\mathbf{V}^{\mathsf{H}}(\mathbf{A}+\mathbf{E})\mathbf{V},\qquad
\|\mathbf{E}\|_2\le50N^2u\|\mathbf{A}\|_2.$$
This $\mathbf{V}$ is the mathematical unitary represented by the log, not a stored matrix whose entries are asserted to be exactly unitary.
:::

::: theorem decl:NLAlib.hessenbergReduceLast_terminates name="Termination on every tape"
For every stored matrix and every tape satisfying the execution contract, the counted loops terminate and append the specified slots. Termination does not require the small-roundoff condition used for backward stability.
:::

## @coverage

The [accumulator program](/explore/algorithms/hessenberg-reduction/implementations/with-accumulator/) adds stored transformation vectors and has its own replay-error guarantee. This page does not present a closed scalar instruction or total scratch certificate, finite exponent-range guarantees, or an identification with the different top-down Householder construction.
