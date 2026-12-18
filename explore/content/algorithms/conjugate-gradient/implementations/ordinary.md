---
uid: 482a436a-f199-5ac7-99f2-9beae17f0e93
kind: implementation
id: ordinary
algorithm: conjugate-gradient
title: Ordinary CG
summary: The standard carried-residual implementation of CG.
status: ready
order: 0
sections_collapsed: true
arithmetic_models:
- id: exact
  arithmetic: exact
- id: relative
  arithmetic: relative-error
  program: relative-blas-matvec
- id: standard
  arithmetic: standard
  program: blas-matvec
  aliases: [sequential, pairwise]
- id: stored-scalar
  arithmetic: standard
  program: stored-scalar
---

CG solves $\mathbf A\mathbf x=\mathbf b$ for a symmetric positive-definite operator. This implementation carries the residual from one step to the next. It stops when the stored residual self-product is no longer positive or the iteration cap is reached.

The exact model accepts a starting guess. The three rounded guarantees assume a zero start. The [exact CG analysis](/explore/algorithms/conjugate-gradient/#section-mathematical-cg-in-exact-arithmetic) describes the mathematical iterate. The [finite-precision Krylov theory](/explore/theory/finite-precision-krylov/) gives background on perturbed recurrences.

::: implementation
schema: implementation/v1
id: cg-output
label: Main theorem
title: Carried-residual CG
procedure:
  output:
  - name: $\widehat{\mathbf x}$
    type: Stored iterate of length $n$
  - name: $\widehat{\mathbf r}$
    type: Stored recurrence residual of length $n$
  - name: $\widehat{\mathbf p}$
    type: Stored search direction of length $n$
  - name: $\widehat\rho$
    type: Retained residual self-product
  algorithm: |-
    Repeat at most $k$ times, while the retained $\rho>0$:

    1. $\mathbf q\gets\operatorname{matvec}(\mathbf A,\mathbf p)$.
    2. $s\gets\operatorname{dot}(\mathbf p,\mathbf q)$.
    3. $\alpha\gets\rho/s$.
    4. $\mathbf x\gets\operatorname{axpy}(\alpha,\mathbf p,\mathbf x)$.
    5. $t\gets-\alpha$.
    6. $\mathbf r\gets\operatorname{axpy}(t,\mathbf q,\mathbf r)$.
    7. $\rho'\gets\operatorname{dot}(\mathbf r,\mathbf r)$.
    8. $\beta\gets\rho'/\rho$.
    9. $\mathbf q\gets\operatorname{copy}(\mathbf r)$.
    10. $\mathbf q\gets\operatorname{axpy}(\beta,\mathbf p,\mathbf q)$.
    11. $\mathbf p\gets\operatorname{copy}(\mathbf q)$.
    12. $\rho\gets\operatorname{copy}(\rho')$.

    Each assignment denotes a computed operation. The call $\operatorname{axpy}(a,\mathbf v,\mathbf w)$ updates $\mathbf w$ in place.
result:
  assumptions: Supply live, separated operands with sufficient capacities.
models:
  exact:
    contract:
      model_note:
        if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: "CG uses [exact Level‑1 BLAS](/explore/operation-models/level-one-blas/#exact-blas) for scalar and vector\
          \ arithmetic and an [exact matrix–vector oracle](/explore/operation-models/matrix-vector-oracle/#exact-matvec-oracle)\
          \ for applications of the operator.\n\nEvery matrix query submits one vector and costs one forward pass. The\
          \ zero-start entry point writes zeros before the same initialization, so it also queries the initial product. "
        absent: CG uses [exact Level‑1 BLAS](/explore/operation-models/level-one-blas/#exact-blas) for scalar and vector
          arithmetic and an [exact matrix–vector oracle](/explore/operation-models/matrix-vector-oracle/#exact-matvec-oracle)
          for applications of the operator.
    procedure:
      input:
      - &id001
        name: $\mathbf A$
        type: Real symmetric positive-definite operator
      - &id002
        name: $\mathbf b$
        type: Right-hand side in $\mathbb R^n$
      - &id003
        name: $k$
        type: Nonnegative iteration cap
      - name: $\mathbf{x}_0$
        type: Initial guess in $\mathbb R^n$
      initialization: 'Initialize from a supplied guess $\mathbf x_0$: copy $\mathbf b$ into $\mathbf r$, subtract $\mathbf
        A\mathbf x_0$, copy $\mathbf r$ into $\mathbf p$, and compute $\rho=\operatorname{dot}(\mathbf r,\mathbf r)$.
        Vector operations and the matrix–vector product are exact primitives.'
      algorithm_sources:
      - decl:NLAlib.Krylov.CG.HSCG.Carried.solve
      - decl:NLAlib.Krylov.CG.HSCG.Carried.step
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Krylov.Oracle.cg
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Krylov.CG.HSCG.Carried.solveRoutine
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Ops.SingletonOracle.table
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Ops.BatchedOperatorOp.matvec
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Ops.SingletonOracle.column
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Krylov.Oracle.cgZero
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Krylov.CG.HSCG.Carried.zeroStartRoutine
    work:
      cost:
        if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: These are upper bounds at the iteration cap. Charge $2n$ for each dot product or axpy and one for each
          scalar division or negation. Copies, tests, constants and work inside the oracles are excluded from local arithmetic.
        absent: The following upper bounds include initialization. Full work and span additionally charge structural
          instructions using the chosen weights.
      resource_bounds:
        if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present:
        - name: Passes
          count: $k+1$
          guarantee: One for initialization and one per executed round.
        - name: Forward products
          count: $k+1$
          guarantee: Each request to $\mathbf{A}$ has width one.
        - name: Adjoint products
          count: $0$
          guarantee: Only forward batches are requested.
        - name: Local arithmetic
          count: $4n+k(10n+3)$
          guarantee: Initialization costs $4n$. Each round adds two dot products, three axpy updates, two divisions and
            one negation.
      operations:
      - name: Matrix–vector oracle
        primitive: matvec
        contract: true
        oracle: matvec calls
        count: $\leq k+1$
        guarantee: Returns the exact product with the supplied operator.
      - name: Vector operations
        count: $\leq 7k+4$
        call_unit: vector calls
        guarantee: One call acts on length-$n$ vectors. The bound adds the dot products, AXPYs and vector copies, including
          initialization.
        operations:
        - name: Dot product
          primitive: dot-product
          contract: true
          count: $\leq 2k+1$
          guarantee: Returns the exact inner product of the two vectors.
        - name: Scaled vector addition
          primitive: axpy
          contract: true
          count: $\leq 3k+1$
          guarantee: Updates the destination to its exact value plus the scalar times the source.
        - name: Vector copy
          primitive: vector-copy
          contract: true
          count: $\leq 2k+2$
          guarantee: Copies the stored vector exactly.
      - name: Scalar arithmetic and copies
        count: $O(k+1)$
        unit: instructions
        guarantee: Exact divisions, negations and copies; all divisions reached by this run have nonzero denominators.
      - name: Positivity test
        primitive: positive-test
        contract: true
        count: $\leq k$
        guarantee: Returns true exactly when the decoded residual self-product is positive.
      other_work:
        count: $O(k+1)$ scalar and control instructions
        guarantee: Scalar operations, tests and control take a constant number of instructions per round and at initialization.
          At linear work per vector call, all work outside the oracles is $O((n+1)(k+1))$ work units.
    space:
      peak_memory: $4n+1+S$ abstract cells
      storage:
      - name: Supplied storage
        count: $4n+1$
      - name: Scratch
        count: $S=\operatorname{staticPeak}(R,P)$
        details: $P$ is the displayed solver closed over its buffers, and $R$ is its resource model. This static bound
          includes scoped allocations, primitive workspace and query reservation; it is independent of the particular
          right-hand side.
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present:
          name: Output entries
          count: $3n+1$
          details: Caller-owned real entries.
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present:
          name: Peak scratch entries
          count: $n+3$
          details: Upper bound for explicit temporary storage.
      memory_notes: $S$ bounds temporary storage, including primitive and query workspace. The operator’s backing storage
        is separate. The output is part of the supplied storage. Explicit scratch excludes workspace inside primitive
        operations.
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.CG.HSCG.Carried.staticCost_solve
      - decl:NLAlib.Krylov.CG.HSCG.Carried.staticPeak_solve_le
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Ops.BatchedOperatorOp.matvec_oracleCost
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Krylov.Oracle.cg_oracleCost
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Krylov.CG.HSCG.Carried.solveCount
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Krylov.CG.HSCG.Carried.solvePeak
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Ops.SingletonOracle.count_le
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Ops.SingletonOracle.peak_le
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Krylov.Oracle.cgZero_oracleCost
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Ops.exec_within
    result:
      assumptions: Assume exact scalar arithmetic, vector operations, the matrix–vector oracle and decoded positivity
        tests.
      accuracy: |-
        Let $g=\dim\mathcal K(\mathbf A,\mathbf b-\mathbf A\mathbf x_0)$ and $m=\min(k,g)$. The run succeeds and returns

        $$\widehat{\mathbf x}=\mathsf{cg}(\mathbf A,\mathbf b,\mathbf x_0,m).$$

        The returned residual and direction are those of the same exact recurrence, and the stored scalar is the squared residual norm. It stops at the cap or at zero residual.
      sources:
      - decl:NLAlib.Krylov.CG.HSCG.Carried.runs_solve
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Ops.BatchedOperatorOp.matvec_meets
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Krylov.Oracle.cg_meets
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Krylov.CG.HSCG.Carried.solveSpec
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Krylov.Oracle.local_of_contracts
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Ops.SingletonOracle.matvec
      - if_declaration: NLAlib.Krylov.Oracle.cg_oracleCost
        present: decl:NLAlib.Krylov.Oracle.cgZero_meets
  relative:
    contract:
      model_note: This result accepts separate scalar, vector and operator error allowances. [Level 1 BLAS](/explore/operation-models/level-one-blas/)
        and [a normwise matrix–vector oracle](/explore/operation-models/matrix-vector-oracle/#matvec-oracle) can specialize
        the allowances when their bounds meet the theorem hypotheses.
    procedure:
      input:
      - *id001
      - *id002
      - *id003
      initialization: Initialize $\mathbf r$ and $\mathbf p$ by copying $\mathbf b$, then compute $\rho=\operatorname{dot}(\mathbf
        r,\mathbf r)$. The iterate must initially decode to zero.
      algorithm_sources:
      - decl:NLAlib.Krylov.CG.HSCG.Carried.Rounded.solve
      - decl:NLAlib.Krylov.CG.HSCG.Carried.step
    work:
      cost: The upper budget includes initialization and all capped rounds. Oracle work and vector-operation work have
        their declared charges.
      operations:
      - name: Matrix–vector oracle
        primitive: matvec
        contract: true
        oracle: matvec calls
        count: $\leq k$
        guarantee: Returns a product with normwise error at most $e_m\|\mathbf A\|_2\|\mathbf v\|_2$.
      - name: Vector operations
        count: $\leq 7k+3$
        call_unit: vector calls
        guarantee: One call acts on length-$n$ vectors. The bound adds the dot products, AXPYs and vector copies, including
          initialization.
        operations:
        - name: Dot product
          primitive: dot-product
          contract: true
          count: $\leq 2k+1$
          guarantee: Absolute error at most $d_n\sum_i|x_i y_i|$.
        - name: Scaled vector addition
          primitive: axpy
          contract: true
          count: $\leq 3k$
          guarantee: Componentwise absolute error at most $e_a(|y_i|+|\alpha x_i|)$.
        - name: Vector copy
          primitive: vector-copy
          contract: true
          count: $\leq 2k+2$
          guarantee: Copies words exactly.
      - name: Scalar arithmetic and comparisons
        count: $O(k+1)$
        unit: instructions
        guarantee: Scalar operations obey the selected relative-error contracts and positivity tests inspect decoded
          values exactly.
      other_work:
        count: $O(k+1)$ scalar and control instructions
        guarantee: Scalar operations, tests and control take a constant number of instructions per round and at initialization.
          At linear work per vector call, all work outside the oracles is $O((n+1)(k+1))$ work units.
    space:
      peak_memory: $4n+1+S$ abstract cells
      storage:
      - name: Supplied storage
        count: $4n+1$
      - name: Scratch
        count: $S=\operatorname{staticPeak}(R,P)$
        details: $P$ is the selected closed program. The static scratch includes scoped, primitive and query workspace.
      memory_notes: $S$ bounds temporary storage, including primitive and query workspace. The operator’s backing storage
        is separate.
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.CG.HSCG.Carried.Rounded.staticCost_solve
      - decl:NLAlib.Krylov.CG.HSCG.Carried.Rounded.staticPeak_solve_le
    result:
      assumptions: |-
        Start with $\mathbf x_0=\mathbf 0$. Let $\sigma(\mathbf A)\subseteq[a,a']$ with $a>0$, and choose $0\le E\le1/100$ satisfying

        $$3Ea'\le a,\qquad k^2\sqrt k\,E(a'/a)^2\le10^{-5}.$$

        Decoded comparisons are exact. Scalar error is at most $u$, dot error at most $d_n$, vector-update error at most $e_a$, and matrix–vector error at most $e_m\|\mathbf A\|_2\|\mathbf v\|_2$, with $\max\{u,d_n,e_a,e_m\}\le E$.
      accuracy: |-
        Put $\kappa=a'/a$. The run succeeds for some $m\le k$, and its physical output obeys, for $\mathbf A\mathbf x_\star=\mathbf b$,

        $$\begin{aligned}
        \|\mathbf x_\star-\widehat{\mathbf x}\|_{\mathbf A}^2
        &\le 4\left(\frac{\sqrt{2\kappa+1}-1}{\sqrt{2\kappa+1}+1}\right)^{2m}\|\mathbf x_\star\|_{\mathbf A}^2\\
        &\quad+\frac{12000m^2\sqrt m\,E\kappa a'\|\mathbf b\|_2^2}{a^2}
        +\frac{135m^2E\kappa\|\mathbf b\|_2^2}{a}.
        \end{aligned}$$

        Here $\|\mathbf v\|_{\mathbf A}^2=\mathbf v^{\mathsf T}\mathbf A\mathbf v$. If $m<k$, the stored recurrence residual is zero. Reaching the cap alone does not imply a requested tolerance.
      sources:
      - decl:NLAlib.Krylov.CG.HSCG.Carried.Rounded.runs_solve
      - decl:NLAlib.Krylov.CG.HSCG.Carried.Rounded.Output.stable
  standard:
    contract:
      model_note: The [Level‑1 BLAS contract](/explore/operation-models/level-one-blas/#blas) derives vector error coefficients
        from unit roundoff and sequential reduction. The [matrix–vector oracle](/explore/operation-models/matrix-vector-oracle/#matvec-oracle)
        supplies its own error allowance.
    procedure:
      input:
      - *id001
      - *id002
      - *id003
      initialization: Initialize $\mathbf r$ and $\mathbf p$ by copying $\mathbf b$, then compute $\rho=\operatorname{dot}(\mathbf
        r,\mathbf r)$. The iterate must initially decode to zero.
      algorithm_sources:
      - decl:NLAlib.Krylov.CG.HSCG.Carried.Rounded.solve
      - decl:NLAlib.Krylov.CG.HSCG.Carried.step
    work:
      cost: The upper budget includes initialization and all capped rounds. Oracle work and vector-operation work have
        their declared charges.
      operations:
      - name: Matrix–vector oracle
        primitive: matvec
        contract: true
        oracle: matvec calls
        count: $\leq k$
        guarantee: Returns a product with normwise error at most $e_m\|\mathbf A\|_2\|\mathbf v\|_2$.
      - name: Vector operations
        count: $\leq 7k+3$
        call_unit: vector calls
        guarantee: One call acts on length-$n$ vectors. The bound adds the dot products, AXPYs and vector copies, including
          initialization.
        operations:
        - name: Dot product
          primitive: dot-product
          contract: true
          count: $\leq 2k+1$
          guarantee: Absolute error at most $d_n\sum_i|x_i y_i|$.
        - name: Scaled vector addition
          primitive: axpy
          contract: true
          count: $\leq 3k$
          guarantee: Componentwise absolute error at most $e_a(|y_i|+|\alpha x_i|)$.
        - name: Vector copy
          primitive: vector-copy
          contract: true
          count: $\leq 2k+2$
          guarantee: Copies words exactly.
      - name: Scalar arithmetic and comparisons
        count: $O(k+1)$
        unit: instructions
        guarantee: Scalar operations obey the selected relative-error contracts and positivity tests inspect decoded
          values exactly.
      other_work:
        count: $O(k+1)$ scalar and control instructions
        guarantee: Scalar operations, tests and control take a constant number of instructions per round and at initialization.
          At linear work per vector call, all work outside the oracles is $O((n+1)(k+1))$ work units.
    space:
      peak_memory: $4n+1+S$ abstract cells
      storage:
      - name: Supplied storage
        count: $4n+1$
      - name: Scratch
        count: $S=\operatorname{staticPeak}(R,P)$
        details: $P$ is the selected closed program. The static scratch includes scoped, primitive and query workspace.
      memory_notes: $S$ bounds temporary storage, including primitive and query workspace. The operator’s backing storage
        is separate.
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.CG.HSCG.Carried.Rounded.staticCost_solve
      - decl:NLAlib.Krylov.CG.HSCG.Carried.Rounded.staticPeak_solve_le
    result:
      assumptions: |-
        Start with $\mathbf x_0=\mathbf 0$. Let $\sigma(\mathbf A)\subseteq[a,a']$ with $a>0$, and choose $0\le E\le1/100$ satisfying

        $$3Ea'\le a,\qquad k^2\sqrt k\,E(a'/a)^2\le10^{-5}.$$

        Decoded comparisons are exact. The selected standard profile admits $n$. Its scalar, dot, vector-update, scaling and matvec errors satisfy `Standard.Accuracy`: $\max\{e_m,e_a,16u,16d_n,16e_{\mathrm{scal}}\}\le E$. Sequential summation has $d_n=(1+u)^{\max(1,n)}-1$; pairwise summation uses its own coefficient and admissibility condition.
      accuracy: |-
        Put $\kappa=a'/a$. The run succeeds for some $m\le k$, and its physical output obeys, for $\mathbf A\mathbf x_\star=\mathbf b$,

        $$\begin{aligned}
        \|\mathbf x_\star-\widehat{\mathbf x}\|_{\mathbf A}^2
        &\le 4\left(\frac{\sqrt{2\kappa+1}-1}{\sqrt{2\kappa+1}+1}\right)^{2m}\|\mathbf x_\star\|_{\mathbf A}^2\\
        &\quad+\frac{12000m^2\sqrt m\,E\kappa a'\|\mathbf b\|_2^2}{a^2}
        +\frac{135m^2E\kappa\|\mathbf b\|_2^2}{a}.
        \end{aligned}$$

        Here $\|\mathbf v\|_{\mathbf A}^2=\mathbf v^{\mathsf T}\mathbf A\mathbf v$. If $m<k$, the stored recurrence residual is zero. Reaching the cap alone does not imply a requested tolerance.
      sources:
      - decl:NLAlib.Krylov.CG.HSCG.Carried.Rounded.runs_solve_of_model
      - decl:NLAlib.CGRun.quadForm_sub_x_le_four_mul_pow_add
  stored-scalar:
    contract:
      certified_model:
        profile: rounded-real
        algorithm: NLAlib.Krylov.CG.HSCG.Carried.Rounded.Stored.Certification.scalarCountedAlgorithm
    procedure:
      input:
      - name: $\mathbf A$
        type: Stored real symmetric positive-definite $n\times n$ matrix
      - name: $\mathbf b$
        type: Vector in $\mathbb R^n$
      - name: $k$
        type: Iteration cap
      initialization: The certified stored scalar program starts at zero. Every product reads the stored matrix entry
        by entry; vector operations and dot products are sequential scalar loops.
      algorithm_sources:
      - decl:NLAlib.Krylov.CG.HSCG.Carried.Rounded.Stored.Certification.scalarProgram
    work:
      cost: Work and sequential span are bounded by the same unit-instruction polynomial.
      operation_measure: instructions
      operations:
      - name: Total unit-cost instructions
        count: $O(n^2k+nk+k+n+1)$
        unit: instructions
        guarantee: At most $33n^2k+157nk+242k+50n+127$ instructions, including scalar arithmetic, comparisons, indexing,
          addressing, loops and allocation.
    space:
      peak_memory: $\leq n^2+4n+1+S$ abstract cells
      storage:
      - name: Initial modeled words
        count: $n^2+4n+1$
      - name: Scratch
        count: $S=\operatorname{staticPeak}(R,P_{\mathrm{scalar}})$
        details: The supplied cells include the stored matrix, right-hand side, three output vectors and retained scalar.
          Scratch is that of the actual scalar tree, including all temporary and primitive/query workspace.
      memory_notes: |
        Here $S=\operatorname{staticPeak}(R,P_{\mathrm{scalar}})(n,k)$ for the scalar resource model $R$ and the actual stored scalar program. It includes scoped temporary allocations and primitive and query workspace. The initial modeled words include every supplied output capacity, including entries not reached before early exit. These are abstract payload cells; no native byte or bit-storage estimate is asserted.
    evidence:
      cost_sources:
      - decl:NLAlib.Krylov.CG.HSCG.Carried.Rounded.Stored.Certification.scalarProgram_work_le_and_quadForm_le
    result:
      assumptions: |-
        Start with $\mathbf x_0=\mathbf 0$. Let $\sigma(\mathbf A)\subseteq[a,a']$ with $a>0$, and choose $0\le E\le1/100$ satisfying

        $$3Ea'\le a,\qquad k^2\sqrt k\,E(a'/a)^2\le10^{-5}.$$

        Decoded comparisons are exact. Scalar arithmetic has unit roundoff $u\ge0$. The sequential vector loops and stored matrix–vector product satisfy `Standard.Accuracy` for the common allowance $E$, including $16u\le E$. No BLAS or matvec correctness callback is assumed at this scalar endpoint.
      accuracy: |-
        Put $\kappa=a'/a$. The run succeeds for some $m\le k$, and its physical output obeys, for $\mathbf A\mathbf x_\star=\mathbf b$,

        $$\begin{aligned}
        \|\mathbf x_\star-\widehat{\mathbf x}\|_{\mathbf A}^2
        &\le 4\left(\frac{\sqrt{2\kappa+1}-1}{\sqrt{2\kappa+1}+1}\right)^{2m}\|\mathbf x_\star\|_{\mathbf A}^2\\
        &\quad+\frac{12000m^2\sqrt m\,E\kappa a'\|\mathbf b\|_2^2}{a^2}
        +\frac{135m^2E\kappa\|\mathbf b\|_2^2}{a}.
        \end{aligned}$$

        Here $\|\mathbf v\|_{\mathbf A}^2=\mathbf v^{\mathsf T}\mathbf A\mathbf v$. If $m<k$, the stored recurrence residual is zero. Reaching the cap alone does not imply a requested tolerance.
      finite_execution:
      - source: decl:NLAlib.Krylov.CG.HSCG.Carried.Rounded.Stored.Certification.scalarProgram_work_le_and_quadForm_le
        statement: |
          For a finite backend satisfying the scalar primitive contracts, suppose its index and address admission check succeeds and its payload and source-instruction budgets cover the certified bounds. Then the checked executor succeeds, and the same energy-norm error guarantee above holds on the state it actually returns, under the same numerical hypotheses.

          Peak modeled payload is at most $n^2+4n+1+S$, where $S$ is the scalar program's static peak scratch. Work satisfies the displayed instruction polynomial; admission separately checks that the full source-instruction manifest fits the machine's instruction budget. Admission includes word legality and the selected finite index width; no successful-run premise is assumed.
      - source: decl:NLAlib.Krylov.CG.HSCG.Carried.Rounded.Stored.Certification.scalarProgram_norm_sub_mulVec_le
        statement: |
          **Attainable true-residual accuracy.** Under the stored scalar model's assumptions above, additionally require $0<E\le1/100$, $0<a\le a'$, $k>0$, and

          $$k\ge k_\star(\kappa,E)=\left\lceil\frac{\sqrt{2\kappa+1}+1}{2}\log\!\left(\frac{\sqrt{2\kappa+1}}{4E}\right)\right\rceil_+,$$

          where $\kappa=a'/a$ and $\lceil\cdot\rceil_+$ is the nonnegative integer ceiling. Retain both precision restrictions $3Ea'\le a$ and $k^2\sqrt k\,E\kappa^2\le10^{-5}$. For every solution $\mathbf A\mathbf x_\star=\mathbf b$, the iterate actually stored by this zero-start program satisfies

          $$\|\mathbf b-\mathbf A\widehat{\mathbf x}\|_2\le(11k+8)Ea'\left(\|\mathbf x_\star\|_2+\frac{\|\mathbf x_\star\|_{\mathbf A}}{\sqrt a}\right).$$

          This bounds the true residual, including when the program exits early with a zero recurrence residual. The lower bound on the cap and its precision window must hold together; they restrict the admissible condition numbers. The same instruction and modeled-payload bounds apply. For a finite backend, require the primitive contracts, legal words, successful index/address admission and sufficient payload and source-instruction budgets; the guarantee then holds on the state returned by the checked executor.
      sources:
      - result:cg-scalar-rounded-operation-count-energy-error
      - decl:NLAlib.Krylov.CG.HSCG.Carried.Rounded.Stored.Certification.scalarSpecification
::: end-implementation

## @analysis Stored scalar error bound

{{ statement:cg-scalar-rounded-operation-count-energy-error }}
