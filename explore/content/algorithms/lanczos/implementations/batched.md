---
uid: a32dd841-5524-5fcb-8523-bfeb263627e1
kind: implementation
id: batched
algorithm: lanczos
title: Lanczos with a matrix oracle
summary: Generate a guarded three-term recurrence with one forward request per round.
status: ready
order: 6
requires_certificate: NLAlib.Krylov.Oracle.lanczos_oracleCost
implementation_declarations:
- NLAlib.Krylov.Oracle.lanczos
- NLAlib.Krylov.Lanczos.solveRoutine
- NLAlib.Krylov.Lanczos.solve
- NLAlib.Krylov.Lanczos.advance
- NLAlib.Ops.SingletonOracle.table
- NLAlib.Ops.BatchedOperatorOp.matvec
- NLAlib.Ops.SingletonOracle.column
arithmetic_models:
- id: exact
  custom_model: true
  title: Exact real arithmetic with batched matrix access
  guarantees: The [spectral oracle model](/explore/library/declarations/NLAlib.Ops.RealKernels.denseSpectralOracle/) supplies exact scalar operations, vector kernels and comparisons. The solver can read $\mathbf{A}$ only by submitting a block.
---

::: implementation
schema: implementation/v1
id: batched-execution
label: Main theorem
title: Lanczos with a matrix oracle
procedure:
  input:
  - name: $\mathbf{A}$
    type: Hidden real $n\times n$ matrix
  - name: $\mathbf{b}$
    type: Input vector in $\mathbb{R}^n$
  - name: $k$
    type: Iteration cap
  output:
  - name: $\mathbf{V}$
    type: Array with $k+1$ basis slots
  - name: $\mathbf{c}$
    type: Packed tridiagonal coefficients and norm data
  algorithm: Normalize $\mathbf{b}$ when nonzero. For each active column $\mathbf{v}_j$, query $\mathbf{A}\mathbf{v}_j$,
    subtract the previous and current basis components and normalize the remainder if possible.
  algorithm_sources:
  - decl:NLAlib.Krylov.Oracle.lanczos
  - decl:NLAlib.Krylov.Lanczos.solveRoutine
  - decl:NLAlib.Krylov.Lanczos.solve
  - decl:NLAlib.Krylov.Lanczos.advance
  - decl:NLAlib.Ops.SingletonOracle.table
  - decl:NLAlib.Ops.BatchedOperatorOp.matvec
  - decl:NLAlib.Ops.SingletonOracle.column
models:
  exact:
    contract:
      model_note: The [spectral oracle model](/explore/library/declarations/NLAlib.Ops.RealKernels.denseSpectralOracle/)
        supplies exact scalar operations, vector kernels and comparisons. The solver can read $\mathbf{A}$ only by submitting
        a block.
      model_definition: |-
        One forward batch of width $w$ costs one pass and $w$ products. A vector occupies a block of width one. Every recurrence uses local scalar and BLAS operations. No spectral operation is called.

        For local arithmetic, charge $2n$ for a dot product or an axpy, $n$ for reciprocal scaling and one for negation, division or square root. Exclude copies, tests, constants and work inside oracle calls. The counts are upper bounds at the cap. Early termination can save passes and local work.
    work:
      cost: Initialization uses one dot and normalization. Each round adds two dots, two axpy updates, two negations,
        a square root and a scaling.
      operations:
      - name: Passes
        count: $k$
        guarantee: One per executed round.
      - name: Forward products
        count: $k$
        guarantee: Each request to $\mathbf{A}$ has width one.
      - name: Adjoint products
        count: $0$
        guarantee: Only forward batches are requested.
      - name: Local arithmetic
        count: $3n+1+k(9n+3)$
        guarantee: Initialization uses one dot and normalization. Each round adds two dots, two axpy updates, two negations,
          a square root and a scaling.
    space:
      storage:
      - name: Output entries
        count: $(k+1)n+2k+2$
        details: Caller-owned real entries.
      - name: Peak scratch entries
        count: $2n+2$
        details: Upper bound for explicit temporary storage.
      memory_notes: The caller supplies separate state buffers. The scratch bound excludes primitive workspace and the
        returned arrays. The block adapter uses the existing vector buffers.
    evidence:
      cost_sources:
      - decl:NLAlib.Ops.BatchedOperatorOp.matvec_oracleCost
      - decl:NLAlib.Krylov.Oracle.lanczos_oracleCost
      - decl:NLAlib.Krylov.Lanczos.solveCount
      - decl:NLAlib.Krylov.Lanczos.solvePeak
      - decl:NLAlib.Ops.SingletonOracle.count_le
      - decl:NLAlib.Ops.SingletonOracle.peak_le
      - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
      - decl:NLAlib.Ops.exec_within
    result:
      assumptions: Use a real symmetric matrix and exact kernels. The starting vector may vanish. Supply space for all
        $k+1$ columns and the coefficient array.
      accuracy: The packed output satisfies the exact guarded Lanczos recurrence through termination or the cap. A zero
        norm stops the recurrence before division.
      sources:
      - decl:NLAlib.Ops.BatchedOperatorOp.matvec_meets
      - decl:NLAlib.Krylov.Oracle.lanczos_meets
      - decl:NLAlib.Krylov.Lanczos.solveSpec
      - decl:NLAlib.Krylov.Oracle.local_of_contracts
      - decl:NLAlib.Ops.SingletonOracle.matvec
::: end-implementation

{{ generated:implementation-source }}
