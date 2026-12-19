---
uid: 0431b59e-2dd1-507b-b6b1-df2e76cdb212
kind: implementation
id: batched
algorithm: lsmr
title: LSMR with Golub–Kahan bidiagonalization
summary: Use a second sequence of rotations for the normal residual.
status: ready
order: 2
requires_certificate: NLAlib.Krylov.OracleSolvers.lsmr_meets
implementation_declarations:
- NLAlib.Krylov.OracleSolvers.lsmr
- NLAlib.Krylov.OracleSolvers.clear
- NLAlib.Krylov.OracleSolvers.normalizeVector
- NLAlib.Krylov.OracleSolvers.rotate
- NLAlib.Krylov.OracleSolvers.quotient
- NLAlib.Krylov.OracleSolvers.bidiagonal
- NLAlib.Krylov.OracleSolvers.mrUpdate
arithmetic_models:
- id: exact
  analyses: [lsmr/exact]
  signature_routine: NLAlib.Krylov.OracleSolvers.lsmr
  title: Exact real arithmetic with batched matrix access
  guarantees: Count calls to a fixed hidden matrix and charge the local operations separately.
---

::: implementation
schema: implementation/v1
id: batched-resources
label: Main theorem
title: LSMR with Golub–Kahan bidiagonalization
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

    The first rotation eliminates the subdiagonal entry. The second acts on the transposed triangular factor. Retain the two pivots and update two search directions before starting the next step.

    Norms use a dot product followed by a square root. A zero vector stays zero at normalization. A zero pivot gives the identity rotation and a zero quotient. The iteration count stays fixed after breakdown.
  algorithm_sources:
  - decl:NLAlib.Krylov.OracleSolvers.lsmr
  - decl:NLAlib.Krylov.OracleSolvers.clear
  - decl:NLAlib.Krylov.OracleSolvers.normalizeVector
  - decl:NLAlib.Krylov.OracleSolvers.rotate
  - decl:NLAlib.Krylov.OracleSolvers.quotient
  - decl:NLAlib.Krylov.OracleSolvers.bidiagonal
  - decl:NLAlib.Krylov.OracleSolvers.mrUpdate
models:
  exact:
    contract:
      model_note: Only oracle calls can access the input matrix.
      certified_model:
        profile: dense-spectral-batched
        algorithm: NLAlib.Krylov.OracleSolvers.Certification.lsmrAlgorithm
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
        count: $3(m+n)+3+k(5m+11n+31)$
        guarantee: The static count includes guarded operations.
    space:
      storage:
      - name: Peak scratch entries
        count: $2m+4n+14$
        details: An upper bound excluding kernel-private storage.
      - name: Output entries
        count: $n$
        details: The output has its own buffer.
      memory_notes: Count explicitly allocated entries above the input and output buffers. The bound excludes scratch
        internal to primitive kernels.
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.OracleSolvers.lsmr_oracleCost
      - decl:NLAlib.Krylov.OracleSolvers.lsmr_stmtPeak
      - decl:NLAlib.Krylov.OracleSolvers.lsmr_localWork
      - decl:NLAlib.SpectralKernels.arithmeticPrice
      - decl:NLAlib.Ops.Count.oracle_resources
    result:
      assumptions: Start at zero and use exact local operations and a fixed matrix oracle.
      accuracy: The routine returns the exact LSMR iterate at every horizon, including at breakdown. The iterate and
        its second search direction belong to $\mathcal{K}_k(\mathbf{A}^{\mathsf{T}}\mathbf{A},\mathbf{A}^{\mathsf{T}}\mathbf{b})$.
        Its normal residual is $\mathbf{A}^{\mathsf{T}}(\mathbf{b}-\mathbf{A}\mathbf{x}_k)=f_k\mathbf{z}_k$, where $f_k$
        is the trailing right-hand side and $\mathbf{z}_k$ is the axis from the second rotation. The iterate equals $\mathbf{A}^\dagger\mathbf{b}$
        exactly when this product vanishes.
      finite_execution:
        source: decl:NLAlib.Krylov.OracleSolvers.Certification.lsmr_checked
        statement: The checked program terminates with the stated output under its model contracts. For a finite backend,
          size admission, legal initial words, the primitive contracts and sufficient payload and instruction limits
          give the same guarantee. The program budget includes control and workspace at the supplied prices.
      sources:
      - decl:NLAlib.Krylov.OracleSolvers.lsmr_meets
      - decl:NLAlib.Krylov.OracleSolvers.lsmrSpec
      - decl:NLAlib.Krylov.OracleSolvers.Registers.bidiagonal_run
      - decl:NLAlib.Krylov.OracleSolvers.mrState
      - decl:NLAlib.Krylov.OracleSolvers.mrStep
      - decl:NLAlib.Krylov.OracleSolvers.mrState_normalResidual
      - decl:NLAlib.Krylov.OracleSolvers.mrState_eq_pinv_iff
      - decl:NLAlib.Krylov.OracleSolvers.mrState_mem
      - decl:NLAlib.Krylov.OracleSolvers.shared_directions
      - decl:NLAlib.Krylov.OracleSolvers.gkStep_products
      - decl:NLAlib.Krylov.OracleSolvers.lsmr
      - decl:NLAlib.Ops.IsBatchedOracle
::: end-implementation

{{ generated:implementation-source }}
