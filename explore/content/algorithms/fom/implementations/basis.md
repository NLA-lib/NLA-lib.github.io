---
uid: ef998ee0-34db-5dcc-8de3-afdc1b25251a
kind: implementation
id: basis
algorithm: fom
title: FOM with an Arnoldi basis
summary: Form the projected Galerkin system from stored Arnoldi images.
status: ready
order: 2
requires_certificate: NLAlib.Krylov.OracleSolvers.fom_meets
implementation_declarations:
- NLAlib.Krylov.OracleSolvers.fom
- NLAlib.Krylov.Arnoldi.basis
- NLAlib.SpectralKernels.transpose
- NLAlib.SpectralKernels.pseudoinverse
arithmetic_models:
- id: exact
  analysis_bindings:
    fom/exact:
      source: decl:NLAlib.Krylov.OracleSolvers.fom_meets
      application: >-
        The starting guess is zero. For a singular projection the routine uses the pseudoinverse.
  analyses: [fom/exact]
  signature_routine: NLAlib.Krylov.OracleSolvers.fom
  title: Exact real arithmetic with batched matrix access
  guarantees: Count calls to a fixed hidden matrix and charge the local operations separately.
---

::: implementation
schema: implementation/v1
id: basis-resources
label: Main theorem
title: FOM with an Arnoldi basis
procedure:
  input:
  - name: $\mathbf{A}$
    type: Hidden real $n\times n$ matrix
  - name: $\mathbf{b}$
    type: Right-hand side in $\mathbb{R}^n$
  - name: $k$
    type: Fixed number of iterations, possibly zero
  output:
  - name: $\mathbf{x}_k$
    type: Iterate in $\mathbb{R}^n$
  algorithm: |-
    Store $\mathbf{V}_{k+1}$ and the images $\mathbf{Y}=\mathbf{A}\mathbf{V}_k$ during modified Gram–Schmidt Arnoldi. Zero columns after breakdown keep the prescribed dimensions.

    Form $\mathbf{G}=\mathbf{V}_k^{\mathsf{T}}\mathbf{Y}$ and $\mathbf{d}=\mathbf{V}_k^{\mathsf{T}}\mathbf{b}$. Compute $\mathbf{x}_k=\mathbf{V}_k\mathbf{G}^\dagger\mathbf{d}$. The pseudoinverse selects a minimum-norm least-squares solution if the projected system is singular.
  algorithm_sources:
  - decl:NLAlib.Krylov.OracleSolvers.fom
  - decl:NLAlib.Krylov.Arnoldi.basis
  - decl:NLAlib.SpectralKernels.transpose
  - decl:NLAlib.SpectralKernels.pseudoinverse
models:
  exact:
    contract:
      model_note: Only oracle calls can access the input matrix.
      certified_model:
        profile: dense-spectral-batched
        algorithm: NLAlib.Krylov.OracleSolvers.Certification.fomAlgorithm
      operation_guarantees: Count $2n$ operations per dot product or axpy of length $n$, $n$ for division of a vector
        by a scalar and one per scalar arithmetic operation. Copies, tests and literal loads are free in this arithmetic
        count. Charge $2abc$ for an $a\times b$ by $b\times c$ product. Write $J(t)=S(t,t)+t^2+2t^3$ for a square pseudoinverse
        with SVD price $S$.
    work:
      cost: The Arnoldi budget is $W=(k+1)(3n+1)+k(k+1)(4n+1)/2$. The projected solve uses the stored images.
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
        count: $W+J(k)+2nk^2+4nk+2k^2$
        guarantee: The static count includes guarded operations.
    space:
      storage:
      - name: Peak scratch entries
        count: $n(3k+1)+2k^2+2k+\max\{2,4k^2+k\}$
        details: An upper bound excluding kernel-private storage.
      - name: Output entries
        count: $n$
        details: The output has its own buffer.
      memory_notes: Count explicitly allocated entries above the input and output buffers. The bound excludes scratch
        internal to primitive kernels.
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.OracleSolvers.fom_oracleCost
      - decl:NLAlib.Krylov.OracleSolvers.fom_stmtPeak
      - decl:NLAlib.Krylov.OracleSolvers.fom_localWork
      - decl:NLAlib.SpectralKernels.arithmeticPrice
      - decl:NLAlib.Ops.Count.oracle_resources
    result:
      assumptions: Start at zero and use exact local operations and a fixed matrix oracle.
      accuracy: Lean proves that the routine returns the zero-start Galerkin iterate for every $k$, including after Arnoldi
        breakdown. For positive definite $\mathbf{A}$ this is the CG iterate. A singular projected system uses the pseudoinverse
        and need not have zero projected residual.
      finite_execution:
        source: decl:NLAlib.Krylov.OracleSolvers.Certification.fom_checked
        statement: The checked program terminates with the stated output under its model contracts. For a finite backend,
          size admission, legal initial words, the primitive contracts and sufficient payload and instruction limits
          give the same guarantee. The program budget includes control and workspace at the supplied prices.
      sources:
      - decl:NLAlib.Krylov.OracleSolvers.fom_meets
      - decl:NLAlib.Krylov.OracleSolvers.fom_eq
      - decl:NLAlib.Krylov.OracleSolvers.fomSpec
      - decl:NLAlib.Krylov.OracleSolvers.fom
      - decl:NLAlib.Ops.IsBatchedOracle
::: end-implementation

{{ generated:implementation-source }}
