---
uid: c4e1ec40-3371-5d61-bee7-0554f6ba0b26
kind: implementation
id: batched
algorithm: block-conjugate-gradient
title: Block conjugate gradient
summary: Advance a block of right-hand sides in one batch per iteration.
status: ready
order: 2
requires_certificate: NLAlib.Krylov.OracleSolvers.blockCG_meets
implementation_declarations:
- NLAlib.Krylov.OracleSolvers.blockCG
- NLAlib.Krylov.OracleSolvers.clear
- NLAlib.Krylov.OracleSolvers.blockUpdate
- NLAlib.SpectralKernels.transpose
- NLAlib.SpectralKernels.pseudoinverse
arithmetic_models:
- id: exact
  analyses: [block-conjugate-gradient/exact]
  signature_routine: NLAlib.Krylov.OracleSolvers.blockCG
  title: Exact real arithmetic with batched matrix access
  guarantees: Count calls to a fixed hidden matrix and charge the local operations separately.
---

::: implementation
schema: implementation/v1
id: batched-resources
label: Main theorem
title: Block conjugate gradient
procedure:
  input:
  - name: $\mathbf{A}$
    type: Hidden symmetric positive definite $n\times n$ matrix
  - name: $\mathbf{B}$
    type: Block of $\ell$ right-hand sides in $\mathbb{R}^{n\times\ell}$
  - name: $k$
    type: Fixed number of iterations, possibly zero
  output:
  - name: $\mathbf{X}_k$
    type: Solution block in $\mathbb{R}^{n\times\ell}$
  algorithm: |-
    Start with $\mathbf{R}=\mathbf{P}=\mathbf{B}$ and $\mathbf{G}=\mathbf{R}^{\mathsf{T}}\mathbf{R}$. Query $\mathbf{Q}=\mathbf{A}\mathbf{P}$ and compute $\mathbf{D}=(\mathbf{P}^{\mathsf{T}}\mathbf{Q})^\dagger\mathbf{G}$. Add $\mathbf{P}\mathbf{D}$ to the iterate and subtract $\mathbf{Q}\mathbf{D}$ from the residual.

    Set $\mathbf{S}=\mathbf{R}^{\mathsf{T}}\mathbf{R}$. Replace the direction by $\mathbf{R}+\mathbf{P}\mathbf{G}^\dagger\mathbf{S}$ and replace $\mathbf{G}$ by $\mathbf{S}$. Both small solves use a pseudoinverse, including at rank loss.
  algorithm_sources:
  - decl:NLAlib.Krylov.OracleSolvers.blockCG
  - decl:NLAlib.Krylov.OracleSolvers.clear
  - decl:NLAlib.Krylov.OracleSolvers.blockUpdate
  - decl:NLAlib.SpectralKernels.transpose
  - decl:NLAlib.SpectralKernels.pseudoinverse
models:
  exact:
    contract:
      model_note: Only oracle calls can access the input matrix.
      certified_model:
        profile: dense-spectral-batched
        algorithm: NLAlib.Krylov.OracleSolvers.Certification.blockCGAlgorithm
      operation_guarantees: Count $2n$ operations per dot product or axpy of length $n$, $n$ for division of a vector
        by a scalar and one per scalar arithmetic operation. Copies, tests and literal loads are free in this arithmetic
        count. Charge $2abc$ for an $a\times b$ by $b\times c$ product. Write $J(t)=S(t,t)+t^2+2t^3$ for a square pseudoinverse
        with SVD price $S$.
    work:
      cost: Both Gram solves reuse the same temporary storage. Each pass submits $\ell$ direction columns.
      operations:
      - name: Passes
        count: $k$
        guarantee: Each batch depends on preceding answers.
      - name: Forward products
        count: $k\ell$
        guarantee: Count every column submitted to the forward oracle.
      - name: Adjoint products
        count: $0$
        guarantee: Only the forward oracle is used.
      - name: Local arithmetic
        count: $1+2n\ell^2+k(2J(\ell)+10n\ell^2+4\ell^3+6n\ell)$
        guarantee: The static count includes guarded operations.
    space:
      storage:
      - name: Peak scratch entries
        count: $5n\ell+8\ell^2+\ell+2$
        details: An upper bound excluding kernel-private storage.
      - name: Output entries
        count: $n\ell$
        details: The output has its own buffer.
      memory_notes: Count explicitly allocated entries above the input and output buffers. The bound excludes scratch
        internal to primitive kernels.
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.OracleSolvers.blockCG_oracleCost
      - decl:NLAlib.Krylov.OracleSolvers.blockCG_stmtPeak_le
      - decl:NLAlib.Krylov.OracleSolvers.blockCG_localWork
      - decl:NLAlib.SpectralKernels.arithmeticPrice
      - decl:NLAlib.Ops.Count.oracle_resources
    result:
      assumptions: Start at zero and use exact local operations and a fixed matrix oracle.
      accuracy: The routine returns the solution block of the exact pseudoinverse recurrence. It preserves $\mathbf{R}_k=\mathbf{B}-\mathbf{A}\mathbf{X}_k$
        and keeps every column of $\mathbf{X}_k$ in the order-$k$ block Krylov space. For positive definite $\mathbf{A}$
        each correction is the Galerkin solve on the current search block, even with dependent columns.
      finite_execution:
        source: decl:NLAlib.Krylov.OracleSolvers.Certification.blockCG_checked
        statement: The checked program terminates with the stated output under its model contracts. For a finite backend,
          size admission, legal initial words, the primitive contracts and sufficient payload and instruction limits
          give the same guarantee. The program budget includes control and workspace at the supplied prices.
      sources:
      - decl:NLAlib.Krylov.OracleSolvers.blockCG_meets
      - decl:NLAlib.Krylov.OracleSolvers.blockCGSpec
      - decl:NLAlib.Krylov.OracleSolvers.blockState
      - decl:NLAlib.Krylov.OracleSolvers.blockStep
      - decl:NLAlib.Krylov.OracleSolvers.blockState_residual
      - decl:NLAlib.Krylov.OracleSolvers.blockState_mem
      - decl:NLAlib.Krylov.OracleSolvers.blockState_orthogonal
      - decl:NLAlib.Krylov.OracleSolvers.blockState_correction
      - decl:NLAlib.Krylov.OracleSolvers.blockCG
      - decl:NLAlib.Ops.IsBatchedOracle
::: end-implementation

{{ generated:implementation-source }}
