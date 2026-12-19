---
uid: 413f7ee8-1526-577e-a279-64371f556387
kind: implementation
id: batched
algorithm: lsqr
title: LSQR with Golub–Kahan bidiagonalization
summary: Apply one rotation to each new bidiagonal column.
status: ready
order: 2
requires_certificate: NLAlib.Krylov.OracleSolvers.lsqr_meets
implementation_declarations:
- NLAlib.Krylov.OracleSolvers.lsqr
- NLAlib.Krylov.OracleSolvers.clear
- NLAlib.Krylov.OracleSolvers.normalizeVector
- NLAlib.Krylov.OracleSolvers.rotate
- NLAlib.Krylov.OracleSolvers.quotient
- NLAlib.Krylov.OracleSolvers.bidiagonal
- NLAlib.Krylov.OracleSolvers.qrUpdate
arithmetic_models:
- id: exact
  analyses: [lsqr/exact]
  signature_routine: NLAlib.Krylov.OracleSolvers.lsqr
  title: Exact real arithmetic with batched matrix access
  guarantees: Count calls to a fixed hidden matrix and charge the local operations separately.
---

::: implementation
schema: implementation/v1
id: batched-resources
label: Main theorem
title: LSQR with Golub–Kahan bidiagonalization
procedure:
  input:
  - name: $\mathbf{A}$
    type: Hidden real $m\times n$ matrix
  - name: $\mathbf{b}$
    type: Right-hand side in $\mathbb{R}^m$
  - name: $k$
    type: Fixed number of iterations, possibly zero
  output:
  - name: $\mathbf{x}_k$
    type: Iterate in $\mathbb{R}^n$
  algorithm: |-
    Set $\beta_1=\|\mathbf{b}\|_2$ and normalize $\mathbf{b}$ to get $\mathbf{u}_1$. Query $\mathbf{A}^{\mathsf{T}}\mathbf{u}_1$ and normalize the answer to get $\mathbf{v}_1$ and its original norm $\alpha_1$.

    At step $j$, normalize $\mathbf{A}\mathbf{v}_j-\alpha_j\mathbf{u}_j$ to get $\mathbf{u}_{j+1}$ and $\beta_{j+1}$. Then normalize $\mathbf{A}^{\mathsf{T}}\mathbf{u}_{j+1}-\beta_{j+1}\mathbf{v}_j$ to obtain $\mathbf{v}_{j+1}$ and $\alpha_{j+1}$.

    Rotate away the new subdiagonal. Use the resulting pivot and rotated right-hand side to update the solution along the current search direction, then combine that direction with the new right vector.

    Norms use a dot product followed by a square root. A zero vector stays zero at normalization. A zero pivot gives the identity rotation and a zero quotient. The iteration count stays fixed after breakdown.
  algorithm_sources:
  - decl:NLAlib.Krylov.OracleSolvers.lsqr
  - decl:NLAlib.Krylov.OracleSolvers.clear
  - decl:NLAlib.Krylov.OracleSolvers.normalizeVector
  - decl:NLAlib.Krylov.OracleSolvers.rotate
  - decl:NLAlib.Krylov.OracleSolvers.quotient
  - decl:NLAlib.Krylov.OracleSolvers.bidiagonal
  - decl:NLAlib.Krylov.OracleSolvers.qrUpdate
models:
  exact:
    contract:
      model_note: Only oracle calls can access the input matrix.
      certified_model:
        profile: dense-spectral-batched
        algorithm: NLAlib.Krylov.OracleSolvers.Certification.lsqrAlgorithm
      operation_guarantees: Count $2n$ operations per dot product or axpy of length $n$, $n$ for division of a vector
        by a scalar and one per scalar arithmetic operation. Copies, tests and literal loads are free in this arithmetic
        count.
    work:
      cost: The initial adjoint product is charged even for zero iterations.
      operations:
      - name: Passes
        count: $2k+1$
        guarantee: Each batch depends on preceding answers.
      - name: Forward products
        count: $k$
        guarantee: Count every column submitted to the forward oracle.
      - name: Adjoint products
        count: $k+1$
        guarantee: One initial query and one per iteration.
      - name: Local arithmetic
        count: $3(m+n)+2+k(5m+9n+18)$
        guarantee: The static count includes guarded operations.
    space:
      storage:
      - name: Peak scratch entries
        count: $2m+3n+9$
        details: An upper bound excluding kernel-private storage.
      - name: Output entries
        count: $n$
        details: The output has its own buffer.
      memory_notes: Count explicitly allocated entries above the input and output buffers. The bound excludes scratch
        internal to primitive kernels.
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.OracleSolvers.lsqr_oracleCost
      - decl:NLAlib.Krylov.OracleSolvers.lsqr_stmtPeak
      - decl:NLAlib.Krylov.OracleSolvers.lsqr_localWork
      - decl:NLAlib.SpectralKernels.arithmeticPrice
      - decl:NLAlib.Ops.Count.oracle_resources
    result:
      assumptions: Start at zero and use exact local operations and a fixed matrix oracle.
      accuracy: The routine returns the exact LSQR iterate at every horizon, including at breakdown. It belongs to $\mathcal{K}_k(\mathbf{A}^{\mathsf{T}}\mathbf{A},\mathbf{A}^{\mathsf{T}}\mathbf{b})$.
        Its normal residual is $\mathbf{A}^{\mathsf{T}}(\mathbf{b}-\mathbf{A}\mathbf{x}_k)=u_k f_k\mathbf{v}_{k+1}$,
        where $u_k$ and $f_k$ are the trailing diagonal and right-hand side. The iterate equals $\mathbf{A}^\dagger\mathbf{b}$
        exactly when this product vanishes.
      finite_execution:
        source: decl:NLAlib.Krylov.OracleSolvers.Certification.lsqr_checked
        statement: The checked program terminates with the stated output under its model contracts. For a finite backend,
          size admission, legal initial words, the primitive contracts and sufficient payload and instruction limits
          give the same guarantee. The program budget includes control and workspace at the supplied prices.
      sources:
      - decl:NLAlib.Krylov.OracleSolvers.lsqr_meets
      - decl:NLAlib.Krylov.OracleSolvers.lsqrSpec
      - decl:NLAlib.Krylov.OracleSolvers.Registers.bidiagonal_run
      - decl:NLAlib.Krylov.OracleSolvers.qrState
      - decl:NLAlib.Krylov.OracleSolvers.qrStep
      - decl:NLAlib.Krylov.OracleSolvers.qrState_normalResidual
      - decl:NLAlib.Krylov.OracleSolvers.qrState_eq_pinv_iff
      - decl:NLAlib.Krylov.OracleSolvers.qrState_mem
      - decl:NLAlib.Krylov.OracleSolvers.shared_directions
      - decl:NLAlib.Krylov.OracleSolvers.gkStep_products
      - decl:NLAlib.Krylov.OracleSolvers.lsqr
      - decl:NLAlib.Ops.IsBatchedOracle
::: end-implementation

{{ generated:implementation-source }}
