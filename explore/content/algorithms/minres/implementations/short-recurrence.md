---
uid: 55d31c8e-2165-55f1-aacc-96cea81f5e61
kind: implementation
id: short-recurrence
algorithm: minres
title: MINRES with a short recurrence
summary: Update two search directions using the Lanczos recurrence.
status: ready
order: 2
requires_certificate: NLAlib.Krylov.OracleSolvers.minres_meets
implementation_declarations:
- NLAlib.Krylov.OracleSolvers.minres
- NLAlib.Krylov.OracleSolvers.clear
- NLAlib.Krylov.OracleSolvers.normalizeVector
- NLAlib.Krylov.OracleSolvers.rotate
- NLAlib.Krylov.OracleSolvers.quotient
- NLAlib.Krylov.OracleSolvers.symUpdate
arithmetic_models:
- id: exact
  analysis_bindings:
    minres/exact:
      source: decl:NLAlib.Krylov.OracleSolvers.minres_meets
      application: >-
        Use the unpreconditioned recurrence at the requested horizon. The GMRES identification requires symmetry and invertibility.
  analyses: [minres/exact]
  signature_routine: NLAlib.Krylov.OracleSolvers.minres
  title: Exact real arithmetic with batched matrix access
  guarantees: Count calls to a fixed hidden matrix and charge the local operations separately.
---

::: implementation
schema: implementation/v1
id: short-recurrence-resources
label: Main theorem
title: MINRES with a short recurrence
procedure:
  input:
  - name: $\mathbf{A}$
    type: Hidden symmetric $n\times n$ matrix
  - name: $\mathbf{b}$
    type: Right-hand side in $\mathbb{R}^n$
  - name: $k$
    type: Fixed number of iterations, possibly zero
  output:
  - name: $\mathbf{x}_k$
    type: Iterate in $\mathbb{R}^n$
  algorithm: |-
    Normalize $\mathbf{b}$ to start Lanczos. Apply $\mathbf{A}$ to the current vector and remove the preceding and current Lanczos components. Normalize the residual to produce the next vector.

    Apply the two preceding plane rotations to the new tridiagonal column, then eliminate the subdiagonal entry with one new rotation. Form the new direction from the current Lanczos vector and two stored directions. Update the solution with the rotated right-hand side.

    Norms use a dot product followed by a square root. A zero vector stays zero at normalization. A zero pivot gives the identity rotation and a zero quotient. The iteration count stays fixed after breakdown.
  algorithm_sources:
  - decl:NLAlib.Krylov.OracleSolvers.minres
  - decl:NLAlib.Krylov.OracleSolvers.clear
  - decl:NLAlib.Krylov.OracleSolvers.normalizeVector
  - decl:NLAlib.Krylov.OracleSolvers.rotate
  - decl:NLAlib.Krylov.OracleSolvers.quotient
  - decl:NLAlib.Krylov.OracleSolvers.symUpdate
models:
  exact:
    contract:
      model_note: Only oracle calls can access the input matrix.
      certified_model:
        profile: dense-spectral-batched
        algorithm: NLAlib.Krylov.OracleSolvers.Certification.minresAlgorithm
      operation_guarantees: Count $2n$ operations per dot product or axpy of length $n$, $n$ for division of a vector
        by a scalar and one per scalar arithmetic operation. Copies, tests and literal loads are free in this arithmetic
        count.
    work:
      cost: Five vectors and twelve scalar cells suffice for all steps.
      operations:
      - name: Passes
        count: $k$
        guarantee: Each batch depends on preceding answers.
      - name: Forward products
        count: $k$
        guarantee: Count every column submitted to the forward oracle.
      - name: Adjoint products
        count: $0$
        guarantee: Only the forward oracle is used.
      - name: Local arithmetic
        count: $3n+1+k(17n+24)$
        guarantee: The static count includes guarded operations.
    space:
      storage:
      - name: Peak scratch entries
        count: $5n+12$
        details: An upper bound excluding kernel-private storage.
      - name: Output entries
        count: $n$
        details: The output has its own buffer.
      memory_notes: Count explicitly allocated entries above the input and output buffers. The bound excludes scratch
        internal to primitive kernels.
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.OracleSolvers.minres_oracleCost
      - decl:NLAlib.Krylov.OracleSolvers.minres_stmtPeak
      - decl:NLAlib.Krylov.OracleSolvers.minres_localWork
      - decl:NLAlib.SpectralKernels.arithmeticPrice
      - decl:NLAlib.Ops.Count.oracle_resources
    result:
      assumptions: Start at zero and use exact local operations and a fixed matrix oracle.
      accuracy: The routine returns the unpreconditioned Paige–Saunders iterate at every horizon, including at zero pivots.
        For symmetric invertible $\mathbf{A}$ the result equals the zero-start GMRES iterate.
      finite_execution:
        source: decl:NLAlib.Krylov.OracleSolvers.Certification.minres_checked
        statement: The checked program terminates with the stated output under its model contracts. For a finite backend,
          size admission, legal initial words, the primitive contracts and sufficient payload and instruction limits
          give the same guarantee. The program budget includes control and workspace at the supplied prices.
      sources:
      - decl:NLAlib.Krylov.OracleSolvers.minres_meets
      - decl:NLAlib.Krylov.OracleSolvers.minres_gmres_meets
      - decl:NLAlib.Krylov.OracleSolvers.shortState
      - decl:NLAlib.Krylov.OracleSolvers.shortStep
      - decl:NLAlib.Krylov.OracleSolvers.shortState_eq
      - decl:NLAlib.Krylov.OracleSolvers.shortState_x_eq_gmresIterate
      - decl:NLAlib.Krylov.OracleSolvers.minres
      - decl:NLAlib.Ops.IsBatchedOracle
::: end-implementation

{{ generated:implementation-source }}
