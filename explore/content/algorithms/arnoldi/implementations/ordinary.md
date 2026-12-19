---
uid: 82590ab3-1ce7-59a7-93c5-90cf80ed66c7
kind: implementation
id: ordinary
algorithm: arnoldi
title: Arnoldi with retained matrix products
summary: Build a Krylov basis and keep the images needed for projected solves.
status: ready
order: 6
requires_certificate: NLAlib.Krylov.Arnoldi.basis_oracleCost
implementation_declarations:
- NLAlib.Krylov.Arnoldi.basis
- NLAlib.Krylov.Arnoldi.advance
- NLAlib.MGS.factorColumn
- NLAlib.Ops.BatchedOperatorOp.matvec
- NLAlib.Ops.SingletonOracle.column
arithmetic_models:
- id: exact
  analysis_bindings:
    arnoldi/exact:
      source: decl:NLAlib.Krylov.Arnoldi.basis_meets
      application: >-
        Use the computed basis and its retained images for the same starting vector and horizon $k$.
  analyses: [arnoldi/exact]
  title: Exact real arithmetic with batched matrix access
  guarantees: Use exact real kernels. Each access to $\mathbf{A}$ is one forward batch of width one.
---

::: implementation
schema: implementation/v1
id: ordinary-execution
label: Main theorem
title: Arnoldi with retained matrix products
procedure:
  input:
  - name: $\mathbf{A}$
    type: Hidden real $n\times n$ matrix
  - name: $\mathbf{b}$
    type: Input vector in $\mathbb{R}^n$
  - name: $k$
    type: Number of steps, possibly zero
  output:
  - name: $\mathbf{V}$
    type: $n\times(k+1)$ basis block
  - name: $\mathbf{Y}$
    type: $n\times k$ block of forward products
  algorithm: |-
    Normalize $\mathbf{b}$ to obtain the first column. At step $j$, query $\mathbf{y}_j=\mathbf{A}\mathbf{v}_j$ and keep it in $\mathbf{Y}$. Apply modified Gram–Schmidt to a copy against all $j$ columns already in $\mathbf{V}$, then normalize to obtain the next column.

    A zero norm produces a zero column. Later steps still query the oracle, so breakdown leaves a zero-padded basis and the same query count.
  algorithm_sources:
  - decl:NLAlib.Krylov.Arnoldi.basis
  - decl:NLAlib.Krylov.Arnoldi.advance
  - decl:NLAlib.MGS.factorColumn
  - decl:NLAlib.Ops.BatchedOperatorOp.matvec
  - decl:NLAlib.Ops.SingletonOracle.column
models:
  exact:
    contract:
      model_note: Use exact real kernels. Each access to $\mathbf{A}$ is one forward batch of width one.
      certified_model:
        profile: blas-batched
        algorithm: NLAlib.Krylov.Arnoldi.Certification.algorithm
      operation_guarantees: Count $2n$ for a dot product or an axpy, $n$ for scaling and one for a square root or negation.
        Copies, tests and constants have zero arithmetic price. The static budget includes the guarded normalization
        even when a zero norm makes the routine skip it. The same basis routine also runs under the dense spectral model.
        Its local arithmetic cost is unchanged because the routine never calls the SVD kernel.
    work:
      cost: Arnoldi costs $W=(k+1)(3n+1)+\frac{k(k+1)}{2}(4n+1)$ local arithmetic operations in the static budget. There
        are $k+1$ normalizations and $1+\cdots+k$ projections.
      operations:
      - name: Passes
        count: $k$
        guarantee: Each step uses the preceding basis column.
      - name: Forward products
        count: $k$
        guarantee: One column per request.
      - name: Adjoint products
        count: $0$
        guarantee: All products use the forward oracle.
      - name: Local arithmetic
        count: $W$
        guarantee: Includes normalization of the start.
    space:
      storage:
      - name: Peak scratch entries
        count: $2$
        details: Two reusable scalars.
      - name: Output entries
        count: $n(2k+1)$
        details: Both blocks are returned.
      memory_notes: The caller owns both output blocks. Forming the optional Hessenberg matrix separately by dense multiplication
        costs another $2n(k+1)k$ operations.
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.Arnoldi.basis_oracleCost
      - decl:NLAlib.Krylov.Arnoldi.basis_resources
      - if_declaration: NLAlib.Krylov.OracleSolvers.Certification.arnoldi_arithmetic
        present: decl:NLAlib.Krylov.OracleSolvers.Certification.arnoldi_arithmetic
      - decl:NLAlib.SpectralKernels.arithmeticPrice
      - decl:NLAlib.Ops.Count.oracle_resources
      - decl:NLAlib.Ops.exec_within
    result:
      assumptions: Any real square matrix and starting vector are allowed.
      accuracy: The outputs are the modified Gram–Schmidt Arnoldi basis and $\mathbf{Y}=\mathbf{A}\mathbf{V}_k$, where
        $\mathbf{V}_k$ consists of the first $k$ columns. Their product $\mathbf{V}^{\mathsf{T}}\mathbf{Y}$ equals the
        Arnoldi Hessenberg matrix.
      finite_execution:
        source: decl:NLAlib.Krylov.Arnoldi.Certification.run_checked
        statement: The checked program terminates with the stated output under its model contracts. For a finite backend,
          size admission, legal initial words, the primitive contracts and sufficient payload and instruction limits
          give the same guarantee. The program budget includes control and workspace at the supplied prices.
      sources:
      - decl:NLAlib.Krylov.Arnoldi.basis_meets
      - decl:NLAlib.Krylov.Arnoldi.projected_eq
::: end-implementation

{{ generated:implementation-source }}
