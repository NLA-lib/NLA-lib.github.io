---
uid: 5de093d7-cf56-56ec-9346-7f4bf266d732
kind: implementation
id: full-orthogonalization
algorithm: minres
title: MINRES iterate by full orthogonalization
summary: Recover the symmetric MINRES iterate using the GMRES routine.
status: ready
order: 5
requires_certificate: NLAlib.Krylov.Arnoldi.gmres_oracleCost
implementation_declarations:
- NLAlib.Krylov.Arnoldi.gmres
- NLAlib.Krylov.Arnoldi.basis
- NLAlib.Krylov.Arnoldi.advance
- NLAlib.MGS.factorColumn
- NLAlib.Ops.BatchedOperatorOp.matvec
- NLAlib.Ops.SingletonOracle.column
- NLAlib.SpectralKernels.pseudoinverse
arithmetic_models:
- id: exact
  analysis_bindings:
    minres/exact:
      source: decl:NLAlib.Krylov.Arnoldi.gmres_minres_meets
      application: >-
        The equivalence uses an invertible symmetric matrix, the identity preconditioner and a zero start.
  analyses: [minres/exact]
  signature_routine: NLAlib.Krylov.Arnoldi.gmres
  title: Exact real arithmetic with batched matrix access
  guarantees: Use exact real kernels. Each access to $\mathbf{A}$ is one forward batch of width one.
---

::: implementation
schema: implementation/v1
id: full-orthogonalization-execution
label: Main theorem
title: MINRES iterate by full orthogonalization
procedure:
  input:
  - name: $\mathbf{A}$
    type: Hidden real $n\times n$ matrix
  - name: $\mathbf{b}$
    type: Input vector in $\mathbb{R}^n$
  - name: $k$
    type: Number of steps, possibly zero
  output:
  - name: $\mathbf{x}_k$
    type: Approximate solution in $\mathbb{R}^n$
  algorithm: |-
    This implementation uses full Arnoldi storage. Its equivalence to the short MINRES recurrence concerns the returned iterate only.

    Normalize $\mathbf{b}$ to obtain the first column. At step $j$, query $\mathbf{y}_j=\mathbf{A}\mathbf{v}_j$ and keep it in $\mathbf{Y}$. Apply modified Gram–Schmidt to a copy against all $j$ columns already in $\mathbf{V}$, then normalize to obtain the next column.

    A zero norm produces a zero column. Later steps still query the oracle, so breakdown leaves a zero-padded basis and the same query count.

    Compute $\mathbf{c}=\mathbf{Y}^{\dagger}\mathbf{b}$ using a local SVD. Return $\mathbf{x}_k=\mathbf{V}_k\mathbf{c}$, using the first $k$ columns of the basis. Neither multiplication needs another oracle call.
  algorithm_sources:
  - decl:NLAlib.Krylov.Arnoldi.gmres
  - decl:NLAlib.Krylov.Arnoldi.basis
  - decl:NLAlib.Krylov.Arnoldi.advance
  - decl:NLAlib.MGS.factorColumn
  - decl:NLAlib.Ops.BatchedOperatorOp.matvec
  - decl:NLAlib.Ops.SingletonOracle.column
  - decl:NLAlib.SpectralKernels.pseudoinverse
models:
  exact:
    contract:
      model_note: Use exact real kernels. Each access to $\mathbf{A}$ is one forward batch of width one.
      certified_model:
        profile: dense-spectral-batched
        algorithm: NLAlib.Krylov.OracleSolvers.Certification.gmresAlgorithm
      operation_guarantees: Count $2n$ for a dot product or an axpy, $n$ for scaling and one for a square root or negation.
        Copies, tests and constants have zero arithmetic price. The static budget includes the guarded normalization
        even when a zero norm makes the routine skip it. Charge $2abc$ for multiplying $a\times b$ and $b\times c$ matrices.
        Write $S(n,k)$ for the chosen SVD price and $t=\min(n,k)$.
    work:
      cost: Arnoldi costs $W=(k+1)(3n+1)+\frac{k(k+1)}{2}(4n+1)$ local arithmetic operations in the static budget. There
        are $k+1$ normalizations and $1+\cdots+k$ projections. The inverse costs $S(n,k)+tk+2ktn$. Multiplying by the
        right-hand side and lifting the coefficients each cost $2nk$.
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
        count: $W+S(n,k)+tk+2ktn+4nk$
        guarantee: The SVD acts on the retained images.
    space:
      storage:
      - name: Peak scratch entries
        count: $n(3k+1)+k+\max\{2,(2n+2k+1)t\}$
        details: Includes the explicit temporary blocks.
      - name: Output entries
        count: $n$
        details: A single solution vector.
      memory_notes: The routine holds the basis, images, pseudoinverse and coefficients. The two Arnoldi scalars and
        the temporary storage for the inverse are needed at different times. Scratch excludes storage internal to primitive
        kernels.
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.Arnoldi.gmres_oracleCost
      - decl:NLAlib.Krylov.Arnoldi.basis_resources
      - decl:NLAlib.SpectralKernels.arithmeticPrice
      - decl:NLAlib.Ops.Count.oracle_resources
      - decl:NLAlib.Krylov.Arnoldi.gmres_resources
      - decl:NLAlib.SpectralKernels.pseudoinverse_resources
      - decl:NLAlib.Ops.exec_within
    result:
      assumptions: Take $\mathbf{A}$ symmetric and invertible, use the identity preconditioner and start at zero.
      accuracy: The returned vector equals the iterate of the unpreconditioned MINRES recurrence at step $k$.
      finite_execution:
        source: decl:NLAlib.Krylov.OracleSolvers.Certification.gmres_checked
        statement: The checked program terminates with the stated output under its model contracts. For a finite backend,
          size admission, legal initial words, the primitive contracts and sufficient payload and instruction limits
          give the same guarantee. The program budget includes control and workspace at the supplied prices.
      sources:
      - decl:NLAlib.Krylov.Arnoldi.gmres_meets
      - decl:NLAlib.Krylov.Arnoldi.basis_meets
      - decl:NLAlib.Krylov.Arnoldi.gmres_eq
      - decl:NLAlib.Krylov.Arnoldi.gmres_minres_meets
      - decl:Matrix.IsHermitian.minresState_x_eq_gmresIterate
::: end-implementation

{{ generated:implementation-source }}
