---
uid: 3635a6fc-1e6d-55a4-ab3b-07decc3e50ac
kind: implementation
id: full-reorthogonalization
algorithm: lanczos
title: Lanczos with full reorthogonalization
summary: Project each residual twice against all stored basis vectors before normalization.
status: ready
order: 4
library_algorithm: lanczos-reorth
arithmetic_models:
- id: exact
  analysis_bindings:
    lanczos/exact:
      source: decl:NLAlib.Krylov.Lanczos.Reorth.runs_solve_seq
      application: >-
        The exact run uses the same starting vector and horizon. The extra orthogonalization passes
        are charged by this implementation.
  arithmetic: exact
  program: blas-matvec
  analyses:
  - lanczos/exact
  - lanczos/reorthogonalization
- id: standard
  analysis_bindings:
    lanczos/reorthogonalization:
      source: decl:NLAlib.Krylov.Lanczos.Reorth.Rounded.runs_solve_standard
      application: >-
        Use the hypotheses on the two orthogonalization sweeps above for the returned prefix.
        The standard rounding parameters belong to this implementation.
  arithmetic: standard
  program: blas-matvec
  aliases:
  - oracle-blas
  analyses:
  - lanczos/reorthogonalization
- id: stored-scalar
  analysis_bindings:
    lanczos/reorthogonalization:
      source: decl:NLAlib.Krylov.Lanczos.Reorth.Rounded.Stored.Certification.algorithm_checked
      application: >-
        The stored implementation supplies its own scalar and matrix-product error bounds.
        The spectral guarantee above includes the corresponding precision restrictions.
  guarantees: Scalar arithmetic obeys the standard rounding model with unit roundoff $u$. Stored matrix products and
    two-pass basis extension use sequential scalar loops. Their error bounds use the admitted dimension and the rounded
    extension hypotheses.
  analyses:
  - lanczos/reorthogonalization
  arithmetic: standard
  program: stored-scalar
sections_collapsed: true
source_guides:
- docs/algorithms/Lanczos.md
---

Use two classical Gram–Schmidt sweeps per active step. Retain the raw residual norm as well as the norm after projection.

::: implementation
schema: implementation/v1
id: reorth-lanczos-output
label: Main theorem
title: Two-pass Lanczos output
procedure:
  input:
  - name: $\mathbf A$
    type: Real symmetric operator of order $n$
  - name: $\mathbf b$
    type: Starting vector in $\mathbb R^n$
  - name: $k$
    type: Nonnegative iteration cap
  output:
  - name: $\mathbf Q$
    type: $n\times(k+1)$ stored basis capacity
  - name: $\alpha_j,\beta_j,\nu,\nu_j$
    type: $3k+2$ packed coefficients, including the raw norms
  algorithm: |-
    1. Zero the basis, packed coefficients and previous-direction buffer.
    2. Compute the self-dot of $\mathbf b$ and, only if positive, its square root $\nu$; copy and divide $\mathbf b$ to obtain $\mathbf q_1$.
    3. For at most $k$ rounds, while the latest computed self-dot is positive:
       1. $\mathbf p\gets\operatorname{matvec}(\mathbf A,\mathbf q_j)$.
       2. $\mathbf w\gets\operatorname{axpy}(-\beta_{j-1},\mathbf q_{j-1},\mathbf p)$.
       3. $\alpha_j\gets\operatorname{dot}(\mathbf q_j,\mathbf w)$.
       4. $\mathbf w\gets\operatorname{axpy}(-\alpha_j,\mathbf q_j,\mathbf w)$.
       5. Compute the self-dot of $\mathbf w$ and, if positive, save its square root as the raw norm $\nu_j$.
       6. Twice: compute all projection coefficients against $\mathbf q_1,\ldots,\mathbf q_j$, then subtract their vector updates from $\mathbf w$.
       7. Compute the self-dot of the reorthogonalized $\mathbf w$.
       8. Copy $\mathbf q_j$ into the previous-direction buffer.
       9. If the self-dot is positive, compute $\beta_j$ by square root, copy $\mathbf w$ into the next basis column and divide it by $\beta_j$. Otherwise retain initialized zeros.
    4. Return the packed basis and coefficients, releasing scratch.
space:
  memory_notes: All storage is in abstract cells.
result:
  assumptions: Supply a real symmetric operator and live separated buffers with the stated capacities. Decoded comparisons
    are exact.
models:
  exact:
    contract:
      model_note:
        if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: Use [exact Level‑1 BLAS](/explore/operation-models/level-one-blas/#exact-blas), exact scalar operations
          and comparisons, and an [exact matrix–vector oracle](/explore/operation-models/matrix-vector-oracle/#exact-matvec-oracle).
          Each active step submits one column to the batched oracle. Initialization uses no product.
        absent: Use [exact Level‑1 BLAS](/explore/operation-models/level-one-blas/#exact-blas), exact scalar operations
          and comparisons, and an [exact matrix–vector oracle](/explore/operation-models/matrix-vector-oracle/#exact-matvec-oracle).
    procedure:
      algorithm_sources:
      - decl:NLAlib.Krylov.Lanczos.Reorth.solve
      - decl:NLAlib.Krylov.Lanczos.Reorth.cgs2
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Krylov.Oracle.reorthLanczos
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Krylov.Lanczos.Reorth.solveRoutine
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Krylov.Lanczos.Reorth.advance
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Ops.SingletonOracle.table
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Ops.BatchedOperatorOp.matvec
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Ops.SingletonOracle.column
    work:
      cost:
        if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: At cap $k$, charge $2n$ per dot product or axpy, $n$ per vector division and one per negation or square
          root. Local arithmetic excludes copies, tests, constants and work inside the oracle. Early termination can
          reduce these bounds.
        absent: The extra norm costs $2n+1$ per round. Across both sweeps there are at most $k(k+1)$ projections, each
          with a dot, negation and axpy.
      resource_bounds:
        if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present:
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
          count: $3n+1+k(11n+4)+k(k+1)(4n+1)$
          guarantee: The extra norm costs $2n+1$ per round. Across both sweeps there are at most $k(k+1)$ projections,
            each with a dot, negation and axpy.
      operations:
      - name: Matrix–vector oracle
        primitive: matvec
        contract: true
        oracle: matvec calls
        count: $\leq k$
        guarantee: Returns the exact product with the supplied operator.
      - name: Dot product
        primitive: dot-product
        contract: true
        count: $\leq 1+3k+k(k+1)$
        guarantee: Returns the exact inner product, including during both projection sweeps.
      - name: Scaled vector addition
        primitive: axpy
        contract: true
        count: $\leq 2k+k(k+1)$
        guarantee: Adds the scaled vector to the destination exactly.
      - name: Other primitives and tests
        count: $O(n(k+1)+k^2)$
        unit: primitive calls and tests
        guarantee: Copies, comparisons, square roots and vector divisions are exact.
      other_work:
        count: $O((n+1)(k+1)^2)$ other work
        guarantee: Charge linear work for each length-$n$ vector primitive and unit work for scalar and structural instructions.
          Both reorthogonalization passes are included.
    space:
      storage:
      - name: Input entries
        count: $n$
        details: The starting vector is supplied by the caller.
      - name: Output entries
        count: $(k+1)n+3k+2$
        details: Caller-owned real entries.
      - name: Peak scratch entries
        count: $2n+k+3$
        details: Upper bound for explicit temporary storage.
      memory_notes: The caller supplies separate state buffers. The scratch bound excludes primitive workspace and the
        returned arrays. The correction coefficients share the temporary workspace.
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.Lanczos.Reorth.stmtCost_solve
      - decl:NLAlib.Krylov.Lanczos.Reorth.stmtPeak_solve_le
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Ops.BatchedOperatorOp.matvec_oracleCost
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Krylov.Lanczos.Reorth.solveCount
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Krylov.Lanczos.Reorth.solvePeak
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Ops.SingletonOracle.count_le
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Ops.SingletonOracle.peak_le
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Ops.exec_within
    result:
      assumptions: The starting vector may vanish. Use exact scalar, vector, comparison and matrix–vector operations
        at an admitted dimension.
      accuracy: |-
        The run succeeds and stores the exact Lanczos vectors and tridiagonal coefficients. With $g=\dim\mathcal K(\mathbf A,\mathbf b)$ the Krylov grade and $m=\min(k,g)$, the first $m$ columns form an orthonormal basis of $\mathcal K_m(\mathbf A,\mathbf b)$ and

        $$\mathbf T_m=\mathbf Q_m^{\mathsf{T}}\mathbf A\mathbf Q_m.$$

        Breakdown leaves the remaining columns zero. A zero starting vector causes no division. Both projection sweeps preserve the ordinary Lanczos vectors and coefficients. The output also stores the residual norms before projection.
      sources:
      - decl:NLAlib.Krylov.Lanczos.Reorth.runs_solve_seq
      - decl:NLAlib.Krylov.Lanczos.Reorth.Certification.exactReferenceAlgorithm
      - decl:NLAlib.Krylov.Lanczos.Reorth.stmtCost_solve
      - decl:NLAlib.Krylov.Lanczos.Reorth.stmtPeak_solve_le
      - if_declaration: NLAlib.Krylov.Lanczos.Reorth.Output.toOrdinary
        present: decl:NLAlib.Krylov.Lanczos.Reorth.Output.toOrdinary
      - if_declaration: NLAlib.Krylov.Lanczos.Output.hasOrthonormalCols_basisMatrix_iff
        present: decl:NLAlib.Krylov.Lanczos.Output.hasOrthonormalCols_basisMatrix_iff
      - if_declaration: NLAlib.Krylov.Lanczos.Output.range_basisMatrix
        present: decl:NLAlib.Krylov.Lanczos.Output.range_basisMatrix
      - if_declaration: NLAlib.Krylov.Lanczos.Output.tridiagonalMatrix_eq
        present: decl:NLAlib.Krylov.Lanczos.Output.tridiagonalMatrix_eq
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Ops.BatchedOperatorOp.matvec_meets
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Krylov.Oracle.reorthLanczos_meets
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Krylov.Lanczos.Reorth.solveSpec
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Krylov.Oracle.local_of_contracts
      - if_declaration: NLAlib.Krylov.Oracle.reorthLanczos_oracleCost
        present: decl:NLAlib.Ops.SingletonOracle.matvec
  standard:
    contract:
      model_note: The recurrence combines [Level 1 BLAS](/explore/operation-models/level-one-blas/) with [a normwise
        matrix–vector oracle](/explore/operation-models/matrix-vector-oracle/#matvec-oracle). The basis-extension error
        hypotheses remain part of the reorthogonalization theorem.
    procedure:
      algorithm_sources:
      - decl:NLAlib.Krylov.Lanczos.Reorth.solve
      - decl:NLAlib.Krylov.Lanczos.Reorth.cgs2
    work:
      cost: The upper budget includes initialization and both full classical passes. Structural instructions receive
        the declared model weights.
      operations:
      - name: Matrix–vector oracle
        primitive: matvec
        contract: true
        oracle: matvec calls
        count: $\leq k$
        guarantee: Satisfies the selected normwise product-error contract.
      - name: Dot product
        primitive: dot-product
        contract: true
        count: $\leq 1+3k+k(k+1)$
        guarantee: Satisfies the selected dot-product contract, including both passes and saved raw norms.
      - name: Scaled vector addition
        primitive: axpy
        contract: true
        count: $\leq 2k+k(k+1)$
        guarantee: Satisfies the selected componentwise update contract.
      - name: Other primitives and tests
        count: $O(n(k+1)+k^2)$
        unit: primitive calls and tests
        guarantee: Exact initialization, copies and decoded comparisons; square root and componentwise division satisfy
          the selected scalar/BLAS contracts.
      other_work:
        count: $O((n+1)(k+1)^2)$ other work
        guarantee: Charge linear work for each length-$n$ vector primitive and unit work for scalar and structural instructions.
          Both reorthogonalization passes are included.
    space:
      storage:
      - name: Abstract cell
        count: $(k+2)n+3k+2+S$
        details: The supplied payload is the starting vector, basis capacity and packed coefficients. Scratch includes
          the two reusable vectors, scalar cells, growing classical-pass coefficient scratch, primitive workspace and
          query reservation.
        parts:
        - name: Supplied storage
          count: $(k+2)n+3k+2$
        - name: Scratch
          count: $S=\operatorname{staticPeak}(R,P)$
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.Lanczos.Reorth.Certification.original_staticBudget
      - decl:NLAlib.Krylov.Lanczos.Reorth.Certification.staticPeak_program_le
    result:
      assumptions: Let $0\le E\le1/100$. The selected standard BLAS profile admits $n$. With matvec allowance $e_m\|\mathbf
        A\|_2\|\mathbf v\|_2$ and coefficients for scalar, dot, axpy and division errors, require $\max\{e_m,e_a,16u,16d_n,16e_{\mathrm{scal}}\}\le
        E$. Sequential and pairwise profiles retain their own dot coefficient and admissibility condition.
      accuracy: The run succeeds for some $m\le k$ and returns the basis, tridiagonal coefficients, initial norm and
        saved raw norms of its actual two-pass reorthogonalized recurrence. Every executed step retains the local product,
        dot, update and normalization errors of the selected contracts, including the intermediate vectors of both classical
        passes. Unused outputs remain zero; an early exit has zero computed initial norm or zero last coupling. The spectral
        conclusions apply only to a leading prefix whose post-projection norms satisfy $\beta_j>\tau\nu_j$ and whose
        error parameters meet the additional precision and basis-extension hypotheses of the prefix theorem. This prefix
        can be empty. With the projection budget $c$ and basis bound $\eta$ of that theorem, the run parameters are $\varepsilon=E$,
        $\eta_0=\eta$, $\varepsilon_1=2c$, $\varepsilon_2=3c$ and $\varepsilon_3=2(\eta+c)^2$.
      sources:
      - decl:NLAlib.Krylov.Lanczos.Reorth.Certification.algorithm_checked
      - decl:NLAlib.Krylov.Lanczos.Reorth.Rounded.runs_solve_standard
      - decl:NLAlib.Krylov.Lanczos.Reorth.Rounded.Output
      - if_declaration: NLAlib.Krylov.Lanczos.Reorth.Rounded.Output.exists_run_prefix
        present: decl:NLAlib.Krylov.Lanczos.Reorth.Rounded.Output.exists_run_prefix
      - if_declaration: NLAlib.Krylov.Lanczos.Reorth.Rounded.Output.exists_spectral_prefix
        present: decl:NLAlib.Krylov.Lanczos.Reorth.Rounded.Output.exists_spectral_prefix
  stored-scalar:
    contract:
      certified_model:
        profile: rounded-real
        algorithm: NLAlib.Krylov.Lanczos.Reorth.Rounded.Stored.Certification.scalarCountedAlgorithm
    procedure:
      input:
      - name: $\mathbf A$
        type: Stored real symmetric $n\times n$ matrix
      - name: $\mathbf b$
        type: Starting vector in $\mathbb R^n$
      - name: $k$
        type: Nonnegative iteration cap
      algorithm: Both matrix–vector products and vector operations in the listing are expanded into sequential scalar
        loops over the stored words.
      algorithm_sources:
      - decl:NLAlib.Krylov.Lanczos.Reorth.Rounded.Stored.Certification.scalarProgram
    work:
      cost: The unit-instruction bound applies to work and sequential span.
      operations:
      - name: Total unit-cost instructions
        count: $O(n^2k+nk^2+k^2+nk+k+n+1)$
        unit: instructions
        guarantee: At most $33n^2k+92nk^2+152k^2+269nk+581k+58n+179$ instructions, including scalar arithmetic, comparisons,
          indexing, addressing, loops and allocation.
    space:
      storage:
      - name: Abstract cell
        count: $\leq n^2+(k+2)n+3k+2+S$
        details: The supplied payload includes the stored matrix, start vector, basis and all packed coefficients. The
          bound uses the actual scalar tree and includes temporary, primitive and query workspace.
        parts:
        - name: Initial modeled words
          count: $n^2+(k+2)n+3k+2$
        - name: Scratch
          count: $S=\operatorname{staticPeak}(R,P_{\mathrm{scalar}})$
      memory_notes: |
        Here $S=\operatorname{staticPeak}(R,P_{\mathrm{scalar}})(n,k)$ for the scalar resource model $R$ and the actual stored scalar program. It includes scoped temporary allocations and primitive and query workspace. The initial modeled words include every supplied output capacity, including entries not reached before early exit. These are abstract payload cells; no native byte or bit-storage estimate is asserted.
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.Lanczos.Reorth.Rounded.Stored.Certification.eval_countPoly_scalarProgram
      - decl:NLAlib.Krylov.Lanczos.Reorth.Rounded.Stored.Certification.staticBudget
    result:
      assumptions: |-
        Scalar operations obey standard relative rounding with unit roundoff $u\ge0$, and comparisons are exact. Choose $0\le E\le1/100$ satisfying `Lanczos.Rounded.Precision` for the stored product and sequential vector loops. The stored product coefficient is $\sqrt n((1+u)^{2n}-1)$.

        For the additional spectral conclusion, choose $0<\tau\le1$ and $0\le\eta,c\le1/100$. Set $d_n=(1+u)^{\max(1,n)}-1$, $e_a=(1+u)^2-1$ and $\delta=2(2c+2(\eta+c)^2/\tau+E)+E+3c$. For every $0\le j<k$, require

        $$\begin{aligned}
        &(j+2)d_n(1+\eta)^2+\bigl((1+e_a)^{j+1}-1\bigr)\bigl(1+(j+1)(1+d_n)(1+\eta)^2\bigr)\le c,\\
        &\sqrt{3(k+1)}\,2(2c+2(\eta+c)^2/\tau+E)\le\eta,\qquad\delta\le1/100.
        \end{aligned}$$
      accuracy: |-
        The run succeeds for some $m\le k$ and returns the basis, tridiagonal coefficients, initial norm and saved raw norms of its actual two-pass reorthogonalized recurrence. Every executed step retains the local product, dot, update and normalization errors of the selected contracts, including the intermediate vectors of both classical passes. Unused outputs remain zero; an early exit has zero computed initial norm or zero last coupling. A global orthogonality or spectral bound requires the additional prefix conditions below.

        Under the additional spectral conditions, let $r\le m$ be the leading prefix with $\beta_j>\tau\nu_j$. It stops at the first failed inequality. For $r\ge1$, put $e=100(r+1)\delta\|\mathbf A\|_2$. The actual stored basis and tridiagonal obey

        $$\|\mathbf Q_r^{\mathsf T}\mathbf Q_r-\mathbf I\|_2\le\eta,\qquad\lambda_{i+n-r}(\mathbf A)-e\le\lambda_i(\mathbf T_r)\le\lambda_i(\mathbf A)+e\quad(i<r).$$

        Eigenvalues are in decreasing order. The admissible prefix can be empty; nothing is asserted beyond it.
      finite_execution:
        source: decl:NLAlib.Krylov.Lanczos.Reorth.Rounded.Stored.Certification.scalarProgram_work_le_and_spectral
        statement: |
          For a finite backend satisfying the scalar primitive contracts, suppose its index and address admission check succeeds and its payload and source-instruction budgets cover the certified bounds. Then the checked executor succeeds, and the same orthogonality and Ritz-value guarantee above holds on the state it actually returns, under the same numerical hypotheses.

          Peak modeled payload is at most $n^2+(k+2)n+3k+2+S$, where $S$ is the scalar program's static peak scratch. Work satisfies the displayed instruction polynomial; admission separately checks that the full source-instruction manifest fits the machine's instruction budget. Admission includes word legality and the selected finite index width; no successful-run premise is assumed.
      sources:
      - result:lanczos-reorth-scalar-rounded-operation-count-spectral
      - decl:NLAlib.Krylov.Lanczos.Reorth.Rounded.Stored.Certification.scalarSpecification
      - decl:NLAlib.Krylov.Lanczos.Reorth.Rounded.Stored.Certification.scalarAlgorithm
      - decl:NLAlib.Krylov.Lanczos.Reorth.Rounded.Stored.Certification.algorithm_checked
::: end-implementation

## @guide

{{ generated:source-guides }}
