---
kind: implementation
id: blocked
algorithm: cholesky
title: Blocked LU followed by square-root scaling
summary: Clipped scalar LU panels and packed matrix updates produce the lower factor, then each column is scaled by its pivot root.
status: ready
sections_collapsed: true
arithmetic_models:
- id: exact
  guarantees: >-
    Scalar arithmetic is exact after decoding, and comparisons agree with the decoded ordering.
  arithmetic: exact
  program: stored-scalar
implementation_declarations:
- NLAlib.Cholesky.factorBlocked
- NLAlib.Cholesky.blockedWithScratch
- NLAlib.LU.blockedStep
- NLAlib.Cholesky.scaleLuColumns
- NLAlib.Cholesky.scaleLuColumn
---

Clipped scalar LU panels and packed matrix updates produce the lower factor, then each column is scaled by its pivot root.

::: implementation
schema: implementation/v1
id: cholesky-blocked-factorization
label: Main theorem
title: Blocked LU followed by square-root scaling guarantee
procedure:
  input:
  - name: $\mathbf A$
    type: Stored $N\times N$ real matrix
    details: 'Column-major, one numerical word per entry: offset $jN+i$. The source is retained by the declared separated
      interface.'
  - name: $N$
    type: Nonnegative matrix order
  - name: $B$
    type: Positive panel width
  - name: $Q$
    type: Exact ceiling count $Q=(N+B-1)/B$
  output:
  - name: $\mathbf L$
    type: Stored $N\times N$ lower factor
  algorithm: |-
    `NLAlib.Cholesky.factorBlocked` receives $N$, positive block width $B$, and $Q=\lceil N/B\rceil=(N+B-1)/B$. It reads a real SPD matrix $\mathbf A$ and writes a square factor $\mathbf L$. Both caller matrices are column-major, with entry $(i,j)$ at $jN+i$.

    ```text
    if N > 0:
        allocate temporary upper factor U[N*N]
        run the blocked scalar LU routine:
            copy A into a scoped residual R before output initialization
            fill L and U with literal zeros (unit diagonals are written by panel steps)
            for block h = 0,...,Q-1:
                start = h*B; width = min(B,N-start); stop = start+width
                for k = start,...,stop-1:
                    materialize the lower column and upper row from R
                    perform saved-operand panel elimination on the panel rectangles
                pack the lower and upper trailing rectangles
                multiply them with scalar matrix-product loops
                subtract that product from R[stop:N,stop:N]
            release residual and matrix-update workspaces
        for k = 0,...,N-1:
            t = sqrt(U[k,k])
            fill L[0:k,k] with literal zeros
            for i = k,...,N-1: L[i,k] = L[i,k] * t
        release U and root temporary
    ```

    This implementation obtains a unit lower LU factor first and scales its columns. The panel's bottom-right residual correction is delayed until its packed matrix product. All matrix products are actual scalar loops. The last panel is clipped when $B$ does not divide $N$, and widths larger than $N$ are allowed. Copying precedes output writes, so the separate write theorem permits source/output overlap. At $N=0$ the raw body performs no operand frame, allocation or scalar call; the declared input still requires $B>0$ and $Q=0$.
  algorithm_sources:
  - decl:NLAlib.Cholesky.factorBlocked
  - decl:NLAlib.Cholesky.blockedWithScratch
  - decl:NLAlib.LU.blockedStep
  - decl:NLAlib.Cholesky.scaleLuColumns
  - decl:NLAlib.Cholesky.scaleLuColumn
work:
  cost: |-
    With dimensions $(N,B,Q)$, the evaluated work polynomial is
    $$
    \begin{aligned}
    W={}&44N+395BQ+180NB^2Q+180NB^2Q^2\\
     &+49B^2Q+49B^2Q^2+83N^2Q+22NQ\\
     &+33N^2BQ+187NBQ+215Q+44N^2+118.
    \end{aligned}
    $$
    It bounds full scalar/index work and sequential span, including packing, arithmetic and structural instructions. Symbolic clipping produces a conservative bound; oversized blocks can make it loose. No BLAS throughput or elapsed-time claim follows from this count.

    The polynomial bounds full unit-cost instructions and sequential span, including comparisons, addressing, calls, loop control and allocation. It is not a floating-point operation count, parallel span theorem or native elapsed-time estimate.
  operations:
  - name: All charged instructions
    count: $\leq W(N,B,Q)$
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
    count: $\leq 8N^2+2N+3$ cells
    details: This is the format used by the existing real-word certificate. The count includes blank output capacity
      and is not a claim that an arbitrary real occupies one native byte.
    parts:
    - name: Supplied source and output capacities
      count: $2N^2$ cells
    - name: Additional scoped scratch
      count: $\leq 6N^2+2N+3$ cells
  memory_notes: The source, buffer extents and tape position are preserved by the declared output frame; scoped scratch
    is released. A concrete scalar byte width has not been chosen for this abstract certificate. Numerical word formats
    and finite launch admission are separate from this abstract cell bound.
result:
  assumptions: Supply the original input, admissible dimensions, live buffers, blank output capacities and the separation
    required by the declared routine interface. The selected arithmetic model supplies the additional hypotheses below.
  sources:
  - decl:NLAlib.Cholesky.BlockedCertification.eval_countPoly_program
  - decl:NLAlib.Cholesky.BlockedCertification.staticPeak_program_le
models:
  exact:
    contract:
      certified_model:
        profile: scalar-index-exact
        algorithm: NLAlib.Cholesky.BlockedCertification.algorithm
    result:
      assumptions: |-
        The scalar interpreter satisfies `IsScalar` and `IsCmp`; its machine satisfies `ExactModel`. The original input is positive definite. That condition supplies all nonzero Gaussian pivots and all positive roots needed by the adapter.

        For the finite-execution part of the boxed certificate, also require successful `Inputs.checkSize` admission, legal initial words, the backend's `FinitePrimitives` contracts, and payload/instruction caps covering the published specification. These are admission and primitive hypotheses; a successful run is a conclusion.
      accuracy: |-
        For every original real SPD input and valid block controls, the actual program succeeds and returns the canonical `choleskyLower` factor. The factor has positive diagonal and satisfies $\mathbf A=\mathbf L\mathbf L^{\mathsf T}$; its stored upper words are literal zeros. The declared interface preserves the source and every buffer extent, releases scratch and restores the tape position. This includes clipped final panels and empty matrices, without a supplied successful run.

        At those admitted finite sizes, `algorithm_checked` also supplies an actual successful bounded execution. Its output obeys the same numerical specification, all reached index/address accesses are safe, and its observed memory and instruction log obey both the specification and the selected machine caps.
      sources:
      - decl:NLAlib.Cholesky.BlockedCertification.algorithm_checked
      - decl:NLAlib.Ops.Algorithm.finiteOutcome
      - decl:NLAlib.Ops.Specification.FiniteOutcome.machineBounds
::: end-implementation

## Lean implementation

{{ generated:implementation-source }}

## Operations and Storage

::: theorem decl:NLAlib.Cholesky.BlockedCertification.eval_countPoly_program name="Actual blocked-tree instruction polynomial"
With dimensions $(N,B,Q)$, the evaluated work polynomial is
$$
\begin{aligned}
W={}&44N+395BQ+180NB^2Q+180NB^2Q^2\\
 &+49B^2Q+49B^2Q^2+83N^2Q+22NQ\\
 &+33N^2BQ+187NBQ+215Q+44N^2+118.
\end{aligned}
$$
It bounds full scalar/index work and sequential span, including packing, arithmetic and structural instructions. Symbolic clipping produces a conservative bound; oversized blocks can make it loose. No BLAS throughput or elapsed-time claim follows from this count.
:::

::: theorem decl:NLAlib.Cholesky.BlockedCertification.staticPeak_program_le name="Blocked scratch storage"
Additional scoped scratch is at most $6N^2+2N+3$ abstract scalar cells, including the upper factor, blocked LU workspaces and root scaling temporary. Caller source and blank factor add $2N^2$, for total resident allowance $8N^2+2N+3$. These bounds include order zero.
:::

## Accuracy

::: theorem decl:NLAlib.Cholesky.BlockedCertification.algorithm_checked name="Exact blocked Cholesky certificate"
For every original real SPD input and valid block controls, the actual program succeeds and returns the canonical `choleskyLower` factor. The factor has positive diagonal and satisfies $\mathbf A=\mathbf L\mathbf L^{\mathsf T}$; its stored upper words are literal zeros. The declared interface preserves the source and every buffer extent, releases scratch and restores the tape position. This includes clipped final panels and empty matrices, without a supplied successful run.
:::

## Not yet presented

The rounded results on the ordinary right-looking page concern a different tree. This page exposes the reviewed exact blocked certificate.


## Mathematical method

{{ generated:mathematical-method }}
