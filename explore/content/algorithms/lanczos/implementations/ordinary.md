---
uid: 3e7d27af-bd22-5270-936a-7b40d902c55a
kind: implementation
id: ordinary
algorithm: lanczos
title: Ordinary Lanczos
summary: The guarded three-term recurrence with BLAS calls, sequential scalar loops, or a stored dense matrix.
status: ready
order: 3
library_algorithm: lanczos
library_results: false
sections_collapsed: true
arithmetic_models:
- id: oracle-blas
  title: BLAS with oracle
  aliases: [exact, standard]
- id: oracle-arithmetic
  title: Scalar with oracle
- id: stored-scalar
  title: Stored scalar
source_guides:
- docs/algorithms/Lanczos.md
---

Ordinary Lanczos stores the vectors and coefficients of the guarded three-term recurrence. The matrix can be supplied through an oracle or stored entry by entry.

{{ generated:source-guides }}

::: implementation
schema: implementation/v1
id: lanczos-recurrence
label: Main theorem
title: Lanczos recurrence accuracy
procedure:
  output:
  - name: $\mathbf Q$
    type: $n\times(k+1)$ array of Lanczos vectors
  - name: $\mathbf T$
    type: $k\times k$ tridiagonal, stored by its coefficients
  - name: $\nu$
    type: Computed norm of $\mathbf b$
  algorithm: |
    The scalars $\nu$, $\alpha_j$, and $\beta_j$ name slots in the packed coefficient output. For $j\ge1$, $\mathbf q_j$ is column $j$ of $\mathbf Q$.

    1. Zero the outputs and the previous-direction buffer, so $\beta_0=0$ and $\mathbf q_0=\mathbf 0$. Compute $\sigma_0\gets\operatorname{dot}(\mathbf b,\mathbf b)$.
    2. If $\sigma_0>0$, set $\nu\gets\sqrt{\sigma_0}$. Copy $\mathbf b$ to the first column of $\mathbf Q$ and divide it in place by $\nu$ to obtain $\mathbf q_1$.
    3. For $j=1,\dots,k$, continue only while $\sigma_{j-1}>0$:
       1. $\mathbf p_j\gets\operatorname{matvec}(\mathbf A,\mathbf q_j)$.
       2. $\mathbf w_j\gets\operatorname{axpy}(-\beta_{j-1},\mathbf q_{j-1},\mathbf p_j)$.
       3. $\alpha_j\gets\operatorname{dot}(\mathbf q_j,\mathbf w_j)$.
       4. $\mathbf z_j\gets\operatorname{axpy}(-\alpha_j,\mathbf q_j,\mathbf w_j)$.
       5. $\sigma_j\gets\operatorname{dot}(\mathbf z_j,\mathbf z_j)$. Copy $\mathbf q_j$ into the previous-direction buffer.
       6. If $\sigma_j>0$, set $\beta_j\gets\sqrt{\sigma_j}$. Copy $\mathbf z_j$ to column $j+1$ of $\mathbf Q$ and divide it in place by $\beta_j$ to obtain $\mathbf q_{j+1}$. Otherwise $\beta_j$ and $\mathbf q_{j+1}$ retain their initialized zeros.
    4. Return the initialized and computed arrays, releasing scoped scratch.

    $\operatorname{axpy}(a,\mathbf x,\mathbf y)$ updates $\mathbf y$ in place to the computed $\mathbf y+a\mathbf x$. The names $\mathbf p_j,\mathbf w_j,\mathbf z_j$ denote successive contents of one work buffer.
result:
  assumptions: |
    Fix $0\le\varepsilon<1/100$. Let $\mathbf A$ be real symmetric and supply admissible sizes and live, separated buffers with the declared capacities.
  accuracy: |
    Then the routine returns the packed outputs of a [rounded Lanczos recurrence](#rounded-recurrence) for some $0\le m\le k$ steps, with local error allowance $\varepsilon$.

    - **Initialization.** $\nu\ge0$, $\nu=0\iff\mathbf b=\mathbf 0$, and $\|\mathbf b-\nu\mathbf q_1\|_2\le\varepsilon\|\mathbf b\|_2$.
    - **Local errors.** For each completed step $1\le j\le m$, the pseudocode's intermediate vectors satisfy

      $$\begin{aligned}
      \|\mathbf p_j-\mathbf A\mathbf q_j\|_2 &\le \varepsilon\|\mathbf A\|_2\|\mathbf q_j\|_2,\\
      \|\mathbf w_j-\mathbf p_j+\beta_{j-1}\mathbf q_{j-1}\|_2 &\le \varepsilon(\|\mathbf p_j\|_2+|\beta_{j-1}|\|\mathbf q_{j-1}\|_2),\\
      |\alpha_j-\mathbf q_j^\top\mathbf w_j| &\le \varepsilon\|\mathbf q_j\|_2\|\mathbf w_j\|_2,\\
      \|\mathbf z_j-\mathbf w_j+\alpha_j\mathbf q_j\|_2 &\le \varepsilon(\|\mathbf w_j\|_2+|\alpha_j|\|\mathbf q_j\|_2),\\
      \|\beta_j\mathbf q_{j+1}-\mathbf z_j\|_2 &\le \varepsilon\|\mathbf z_j\|_2.
      \end{aligned}$$

    - **Normalization.** $|\|\mathbf q_j\|_2^2-1|\le\varepsilon$ for $1\le j\le m$, and also for $j=m+1$ if $\beta_m>0$. If $m>0$ and $\beta_m=0$, then $\mathbf q_{m+1}=\mathbf 0$.
    - **Stopping.** $\beta_j>0$ for $1\le j<m$ and $\beta_m\ge0$. If $m<k$, then $\nu=0$ when $m=0$ and $\beta_m=0$ when $m>0$. Unused entries are zero.
models:
  oracle-blas:
    contract:
      model_note: The recurrence uses [Level 1 BLAS](/explore/operation-models/level-one-blas/) under the selected standard
        reduction scheme, together with [a normwise matrix–vector oracle](/explore/operation-models/matrix-vector-oracle/#matvec-oracle).
        The spectral-norm allowance and admitted lengths enter the Lanczos theorem.
    procedure:
      input: &id001
      - name: $\mathbf A$
        type: Matrix–vector oracle
        details: |
          Given $\mathbf v\in\mathbb R^n$, returns an approximation to $\mathbf A\mathbf v$ with error at most $e_m\|\mathbf A\|_2\|\mathbf v\|_2$.
      - &id007
        name: $\mathbf b$
        type: $\mathbb R^n$ starting vector
      - &id008
        name: $k$
        type: Nonnegative iteration cap
      algorithm: |
        Operation bindings. The routine invokes `axpy`, `dot`, `copy`, and `scal` (componentwise division) as BLAS primitives. Lean's `Standard.Model.access` supplies their implementations through the selected BLAS profile's table. The matrix–vector product is supplied by the oracle.
      algorithm_sources:
      - decl:NLAlib.Krylov.Lanczos.solve
      - decl:NLAlib.Ops.Standard.Model.access
    work:
      cost: |
        Counts are upper bounds for the guarded program with cap $k$, including initialization. A primitive of length $n$ with count bound $N$ contributes at most $N w(n)$ at its declared per-call price. For example, AXPY contributes at most $2k w_{\rm axpy}(n)$. Total work also includes the other primitives and structural instructions at the model's weights.
      operations:
      - &id002
        name: Matrix–vector oracle
        primitive: matvec
        contract: true
        oracle: matvec calls
        calls:
          shape: Length-$n$ input and output, with an implicit $n\times n$ operator
        count: $\leq k$
        guarantee: |
          Given $\mathbf v$, returns $\widehat{\mathbf w}$ with $\|\widehat{\mathbf w}-\mathbf A\mathbf v\|_2\le e_m\|\mathbf A\|_2\|\mathbf v\|_2$. The model supplies the work and workspace charges.
      - name: BLAS level 1
        count: $\leq 3+7k$
        call_unit: vector calls
        guarantee: |
          Each call on length-$n$ vectors meets its contract in the selected [standard profile](/explore/theory/computational-models/#sequential).
        operations:
        - name: Dot product
          primitive: dot-product
          contract: true
          calls:
            shape: Two vectors of length $n$, scalar output
          count: $\leq 1+2k$
          guarantee: |
            Given length-$n$ vectors $\mathbf x$ and $\mathbf y$, returns a scalar $\widehat s$ with $|\widehat s-\sum_i x_i y_i|\le d_n\sum_i |x_i y_i|$.
        - name: Scaled vector addition
          primitive: axpy
          contract: true
          calls:
            shape: One scalar and two vectors of length $n$, in-place output
          count: $\leq 2k$
          guarantee: |
            Given $\alpha$, $\mathbf x$, and $\mathbf y$, overwrites $\mathbf y$ by $\widehat{\mathbf y}$ with $|\widehat y_i-(y_i+\alpha x_i)|\le e_a(|y_i|+|\alpha x_i|)$ for each $i$.
        - name: Copy
          primitive: vector-copy
          contract: true
          calls:
            shape: Source and destination vectors of length $n$
          count: $\leq 1+2k$
          guarantee: Copies each of the $n$ source words into the corresponding destination position exactly.
        - name: Componentwise division
          primitive: componentwise-division
          contract: true
          calls:
            shape: Vector of length $n$ and scalar divisor
          count: $\leq 1+k$
          guarantee: Given the vector $\mathbf x$ and computed norm $a>0$, overwrites $\mathbf x$ by $\widehat{\mathbf
            x}$ with $|\widehat x_i-x_i/a|\le e_{\mathrm{scal}}|x_i/a|$ for each $i$.
      - name: Scalar arithmetic
        count: $O(k)$
        unit: scalar operations
        guarantee: The routine invokes $\leq 1+3k$ scalar operations directly. BLAS and the oracle charge for their internal
          arithmetic.
        operations:
        - &id003
          name: Square root
          primitive: square-root
          contract: true
          count: $\leq 1+k$
          guarantee: Given $x\ge 0$, returns $\widehat r$ with $|\widehat r-\sqrt{x}|\le u\sqrt{x}$.
        - &id004
          name: Negation
          primitive: negation
          contract: true
          count: $\leq 2k$
          guarantee: Given $x$, returns $-x$ exactly.
      - name: Initialization and tests
        count: $O(nk)$
        unit: instructions
        guarantee: Initialization and tests use $\leq (k+2)n+4k+3$ zero literals and positivity queries combined.
        operations:
        - name: Zero literal
          primitive: zero-literal
          contract: true
          count: $\leq (k+2)n+2k+2$
          guarantee: Takes no operands and writes a word that decodes to exactly $0$.
        - &id005
          name: Positivity query
          primitive: positive-test
          contract: true
          count: $\leq 1+2k$
          guarantee: Reads a stored word with decoded value $x$ and returns true exactly when $x>0$.
      other_work:
        count: $O((n+1)(k+1))$ scalar and control instructions
        guarantee: This counts scalar arithmetic, initialization, tests and structural instructions. Pricing each vector
          call at linear work gives $O((n+1)(k+1))$ work units outside the matvec oracle.
    space:
      peak_memory: $\leq (k+4)n+2k+4+W(n)$ abstract cells
      storage:
      - &id006
        name: Supplied storage
        count: $(k+2)n+2k+2$
      - name: Scoped scratch
        count: $2n+2$
      - name: Primitive workspace
        count: $\leq W(n)$
      memory_notes: $W(n)$ is the largest workspace charge declared for any primitive used, including matvec. The oracle
        accounts for its backing storage separately.
    result:
      assumptions: |
        Suppose the selected [standard profile](/explore/theory/computational-models/#sequential) admits dimension $n$, the primitives meet its contracts, and decoded comparisons are exact. Let $u$ be the scalar unit roundoff. With error coefficients $e_m$, $d_n$, $e_a$, and $e_{\mathrm{scal}}$ for the oracle, dot products, scaled vector addition, and componentwise division, require

        $$\max\{e_m,e_a,16u,16d_n,16e_{\mathrm{scal}}\}\le\varepsilon.$$
      sources:
      - decl:NLAlib.Krylov.Lanczos.Certification.algorithm
      - decl:NLAlib.Krylov.Lanczos.stmtCost_solve
      - decl:NLAlib.Krylov.Lanczos.stmtPeak_solve_le
  oracle-arithmetic:
    contract:
      model_note: Vector updates and reductions execute in [adversarial relative real scalar arithmetic](/explore/operation-models/real-scalar/#rounded-real);
        the matrix action remains [a normwise matrix–vector oracle](/explore/operation-models/matrix-vector-oracle/#matvec-oracle).
    procedure:
      input: *id001
      algorithm: |
        Operation bindings. `Linked.Certification.sequentialTable` composes `Blas.level1Table` with `Blas.sumSeqTable`. The first links `axpy` to an in-place scalar loop and `dot` to a product loop followed by `sum`. The second implements that sum with sequential scalar addition. The `copy` and `scal` operations also use scalar loops. The table keeps `matvec` as an oracle operation.
      algorithm_sources:
      - decl:NLAlib.Krylov.Lanczos.Linked.Certification.program_eq_link
      - decl:NLAlib.Krylov.Lanczos.Linked.Certification.sequentialTable
      - decl:NLAlib.Ops.Blas.level1Table
      - decl:NLAlib.Ops.Blas.sumSeqTable
    work:
      cost: |
        The budget counts scalar primitives and positivity queries. The oracle's work is charged separately.
      operations:
      - *id002
      - name: Scalar arithmetic
        count: $O(nk)$
        unit: scalar operations
        guarantee: |
          These counts cover the scalar expansion of the vector operations.
        operations:
        - name: Addition
          primitive: addition
          contract: true
          count: $\leq 2kn+(1+2k)\max(n-1,0)$
          guarantee: Given $x$ and $y$, returns $\widehat z$ with $|\widehat z-(x+y)|\le u|x+y|$.
        - &id009
          name: Subtraction
          primitive: subtraction
          contract: true
          count: $0$
          guarantee: The primitive for $x-y$ obeys $|\widehat z-(x-y)|\le u|x-y|$. The routine forms its vector differences
            using negation and addition, so this primitive has count $0$.
        - name: Multiplication
          primitive: multiplication
          contract: true
          count: $\leq n(1+4k)$
          guarantee: Given $x$ and $y$, returns $\widehat z$ with $|\widehat z-xy|\le u|xy|$.
        - &id010
          name: Division
          primitive: division
          contract: true
          count: $\leq n(1+k)$
          guarantee: Given $x$ and $y\ne 0$, returns $\widehat z$ with $|\widehat z-x/y|\le u|x/y|$. Lanczos uses a positive
            computed norm as the divisor.
        - *id003
        - *id004
      - name: Copies, literals and tests
        count: $O(nk)$
        unit: instructions
        guarantee: |
          Copies preserve words, literals write zero and comparisons branch on the decoded values.
        operations:
        - &id011
          name: Scalar copy
          primitive: scalar-copy
          contract: true
          count: $\leq (n+1)(1+2k)$
          guarantee: Reads one source word and writes exactly the same word to the destination.
        - name: Zero literal
          primitive: zero-literal
          contract: true
          count: $\leq (k+2)n+4k+3$
          guarantee: Takes no operands and writes a word that decodes to exactly $0$.
        - *id005
      other_work:
        count: $O((n+1)(k+1))$ other work
        guarantee: Charge unit work for linked scalar arithmetic, copies, and control. The initialization terms also
          apply when $k=0$.
    space:
      peak_memory: $\leq (k+2)n+2k+2+S_{\mathrm{seq}}(n,k)$ abstract cells
      storage:
      - *id006
      - name: Scratch
        count: $\leq S_{\mathrm{seq}}(n,k)$
      memory_notes: $S_{\mathrm{seq}}(n,k)$ bounds the scratch of the sequentially lowered program, including temporary
        allocations and primitive and query workspace. The oracle accounts for its backing storage separately.
    result:
      assumptions: |
        Suppose scalar operations satisfy [standard rounding](/explore/theory/computational-models/#standard) with unit roundoff $u$, and decoded comparisons are exact. For the sequential vector loops, set $d_n=(1+u)^{\max(1,n)}-1$ and $e_a=(1+u)^2-1$. With the oracle's matrix–vector error coefficient $e_m$, require

        $$\max\{e_m,e_a,16u,16d_n\}\le\varepsilon.$$
      sources:
      - decl:NLAlib.Krylov.Lanczos.Linked.Certification.specification
      - decl:NLAlib.Krylov.Lanczos.Rounded.runs_solve_seq
      - decl:NLAlib.Krylov.Lanczos.seqSolveCount
  stored-scalar:
    contract:
      certified_model:
        profile: rounded-real
        algorithm: NLAlib.Krylov.Lanczos.Rounded.Stored.Certification.scalarCountedAlgorithm
    procedure:
      input:
      - name: $\mathbf A$
        type: $n\times n$ stored real matrix
        details: The program reads the stored entries and forms each row's dot product with the current vector using
          scalar loops.
      - *id007
      - *id008
      algorithm: |
        Operation bindings. `ContextLinear.table` binds `matvec` to a scalar row-product routine that reads the stored matrix. `RoundedScalarBlas.table` then binds `axpy`, `dot`, `copy`, and `scal` to sequential scalar loops.
      algorithm_sources:
      - decl:NLAlib.Krylov.Lanczos.Rounded.Stored.Certification.scalarProgram
      - decl:NLAlib.Ops.ContextLinear.table
      - decl:NLAlib.Ops.RoundedScalarBlas.table
    work:
      operations:
      - name: Total instructions
        count: $O(n^2k)$
        unit: instructions
        guarantee: |
          The certified bound is $\leq k(33n^2+153n+302)+58n+179$ unit-cost instructions, including arithmetic, comparisons, indexing, addressing, loop control and allocation.
      - name: Scalar arithmetic
        count: $O(n^2k)$
        unit: scalar operations
        guarantee: |
          Each stored matrix–vector product accumulates the $n$ products $A_{ij}v_j$ into each row's sum, starting from zero. It executes $n^2$ additions and $n^2$ multiplications and returns $\widehat{\mathbf w}$ with $\|\widehat{\mathbf w}-\mathbf A\mathbf v\|_2\le e_m\|\mathbf A\|_2\|\mathbf v\|_2$, using the $e_m$ defined in Guarantee.
        operations:
        - name: Addition
          primitive: addition
          contract: true
          count: $\leq kn^2+2kn+(1+2k)\max(n-1,0)$
          guarantee: Given $x$ and $y$, returns $\widehat z$ with $|\widehat z-(x+y)|\le u|x+y|$.
        - *id009
        - name: Multiplication
          primitive: multiplication
          contract: true
          count: $\leq kn^2+n(1+4k)$
          guarantee: Given $x$ and $y$, returns $\widehat z$ with $|\widehat z-xy|\le u|xy|$.
        - *id010
        - *id003
        - *id004
      - name: Copies, literals and tests
        count: $O(nk)$
        unit: instructions
        guarantee: Copies preserve words, literals write zero and comparisons branch on the decoded values.
        operations:
        - *id011
        - name: Zero literal
          primitive: zero-literal
          contract: true
          count: $\leq 2(k+1)n+4k+3$
          guarantee: Takes no operands and writes a word that decodes to exactly $0$. The stored matrix–vector product
            uses it once per row to initialize the accumulator.
        - *id005
    space:
      peak_memory: $\leq n^2+(k+2)n+2k+2+S(n,k)$ modeled words
      storage:
      - name: Initial modeled words
        count: $n^2+(k+2)n+2k+2$
      - name: Scratch
        count: $\leq S(n,k)$
      memory_notes: $S(n,k)=\operatorname{staticPeak}(R,P_{\mathrm{scalar}})(n,k)$, where $R$ is the scalar resource
        model and $P_{\mathrm{scalar}}$ is the actual stored scalar program. The initial modeled words comprise $n^2$
        matrix entries, $n$ starting-vector entries, $(k+1)n$ basis entries and $2k+2$ packed coefficient entries. Scratch
        covers live temporary allocations and primitive and query workspace.
    result:
      assumptions: |
        Suppose scalar operations satisfy [standard rounding](/explore/theory/computational-models/#standard) with unit roundoff $u$, and decoded comparisons are exact. Set $d_n=(1+u)^{\max(1,n)}-1$ and $e_a=(1+u)^2-1$ for the sequential vector loops, and $e_m=\sqrt n\bigl((1+u)^{2n}-1\bigr)$ for the stored matrix–vector product. Require $g=d_n+u(1+d_n)<1$ and, with $t=(u+g)/(1-g)$,

        $$\max\{e_m,d_n,e_a,u,t(2+t)\}\le\varepsilon.$$

        The term $t(2+t)$ bounds the squared-norm error from normalizing a direction.
      accuracy: |
        Under the additional conditions $k>0$, $\mathbf b\ne\mathbf 0$ and $k\varepsilon\le1/100$, the same run also [bounds Ritz residuals](#stored-scalar-rounded).
      finite_execution:
      - source: decl:NLAlib.Krylov.Lanczos.Rounded.Stored.Certification.scalarProgram_work_le_and_ritzResidual
        statement: |
          For a finite backend satisfying the scalar primitive contracts, suppose its index and address admission check succeeds and its payload and source-instruction budgets cover the certified bounds. Then the checked executor succeeds, and the same Ritz residual guarantee above holds on the state it actually returns, under the same numerical hypotheses.

          Peak modeled payload is at most $n^2+(k+2)n+2k+2+S$, where $S$ is the scalar program's static peak scratch. Work satisfies the displayed instruction polynomial; admission separately checks that the full source-instruction manifest fits the machine's instruction budget. Admission includes word legality and the selected finite index width; no successful-run premise is assumed.
      - source: decl:NLAlib.Krylov.Lanczos.Rounded.Stored.Certification.scalarProgram_ritzValues
        statement: |
          **Ritz values and matrix-function approximation.** Under the stored scalar model's assumptions above, additionally require $k>0$, $\mathbf b\ne\mathbf0$ and $k\varepsilon\le1/100$. The returned words contain a positive active prefix of length $1\le q\le k$; if $q<k$, its last computed coupling $\beta_q$ is zero. Let $\mathbf Q_q$, $\mathbf T_q$ and $s$ be its stored basis, tridiagonal matrix and computed input norm, and put $r_q=400q^3\varepsilon\|\mathbf A\|_2$.

          For each unit eigenvector $\mathbf y$ of $\mathbf T_q$ with eigenvalue $\theta$, some eigenvalue $\lambda_j(\mathbf A)$ satisfies

          $$|\theta-\lambda_j(\mathbf A)|\le\beta_q|y_q|+r_q.$$

          Every Ritz value lies in $[\lambda_{\min}(\mathbf A)-r_q,\lambda_{\max}(\mathbf A)+r_q]$, and Paige's bound holds for the same stored vectors:

          $$\bigl|\langle\mathbf Q_q\mathbf y,\beta_q\mathbf q_{q+1}\rangle\bigr|\,|y_q|\le30q^2\varepsilon\|\mathbf A\|_2.$$

          No orthogonality of the stored basis is assumed. There is also a matrix-function conclusion with explicit approximation hypotheses. Suppose $a<a'$, $\sigma(\mathbf A)\subseteq[a,a']$, $\rho\ge r_q$, and a polynomial $p$ of degree below $q$ approximates $f$ uniformly within $\delta$ on $[a-\rho,a'+\rho]$. Suppose $B\ge0$ bounds $|f|$ on that interval, and choose $\eta\le1$ satisfying

          $$\frac{4q^2\sqrt{q+1}}{a'-a+2\rho}\,r_q+\sqrt q\,\varepsilon\le\eta.$$

          Then the mathematical expression formed from those stored factors satisfies

          $$\|f(\mathbf A)\mathbf b-s\mathbf Q_q f(\mathbf T_q)\mathbf e_1\|_2\le\bigl(3\varepsilon B+2(4q\delta+\eta B)\bigr)\|\mathbf b\|_2.$$

          The small matrix function and final products in this expression are evaluated exactly; this theorem does not certify a program that computes them in rounded arithmetic. The same instruction and modeled-payload bounds apply. For a finite backend, additionally require the primitive contracts, legal words, successful index/address admission and sufficient payload and source-instruction budgets; these conclusions then concern the factors in the state returned by the checked executor.
      sources:
      - decl:NLAlib.Krylov.Lanczos.Rounded.Stored.Certification.scalarSpecification
      - decl:NLAlib.Krylov.Lanczos.Rounded.Stored.Certification.scalarCountedAlgorithm
      - decl:NLAlib.Krylov.Lanczos.Rounded.Stored.Certification.scalarAlgorithm
      - decl:NLAlib.Krylov.Lanczos.Rounded.Stored.Certification.algorithm_checked
      - decl:NLAlib.Ops.StoredDense.apply
      - decl:NLAlib.Ops.ScalarProducts.sum
      - result:lanczos-scalar-rounded-operation-count-ritz-residual
::: end-implementation

## Operations and Storage

These statements give the primitive-call and scratch bounds for BLAS with oracle.

{{ statement:nlalib-krylov-lanczos-stmtcost-solve }}

{{ statement:nlalib-krylov-lanczos-stmtpeak-solve-le }}

## Accuracy

### Exact arithmetic

{{ statement:nlalib-krylov-lanczos-runs-solve }}

### Standard rounding

::: definition decl:NLAlib.LanczosRun name="Rounded Lanczos recurrence" id=rounded-recurrence
For a real symmetric matrix, a positive-length rounded run is the three-term recurrence in Paige's ordering with a separate bounded error at each matrix–vector product, vector update, dot product and normalization. The definition specifies the local bounds, near-unit directions and sign conditions on the coupling coefficients for an allowance $0\le\varepsilon\le 1/100$.

The implementation's `Lanczos.Rounded.Output` predicate ties the decoded buffers to this run and its zero padding, and also covers the zero-step case.
:::

{{ statement:nlalib-krylov-lanczos-certification-algorithm-bdfac892 }}

{{ statement:nlalib-krylov-lanczos-certification-ritzalgorithm-78fee89f }}
### Stored scalar program

The stored program replaces vector operations and matrix–vector products with scalar loops over the stored entries. Its work counts scalar and structural instructions.

{{ statement:lanczos-scalar-rounded-operation-count-ritz-residual }}

## Not yet presented

- The explicit Ritz residual bound of the rounded certificate; it is stated here only for the stored scalar program.
- The exact and the BLAS-level rounded certificates of the stored program, in which the matrix is stored and the vector operations remain primitives.
- The finite-precision results about the Lanczos run model are on the theory page [finite-precision Krylov methods](/explore/theory/finite-precision-krylov/), not on this page.

## Mathematical method

{{ generated:mathematical-method }}
