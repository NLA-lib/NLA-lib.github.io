---
uid: ef64853b-00cd-4d99-bbee-48083b56d022
kind: implementation
id: shah-eigh-automatic-scaling
algorithm: hermitian-spectral-bisection
title: Shah’s EIGH with automatic scaling
summary: Compute a Hermitian eigendecomposition of a stored matrix using Frobenius scaling and recursive spectral bisection.
order: 1
status: ready
sections_collapsed: true
requires_certificate: NLAlib.SpectralBisection.RelativeAutomatic.adaptiveScalar_resources
arithmetic_models:
- id: classical-dense
  analyses: [hermitian-spectral-bisection/shah-eigh]
  title: Adversarial relative real scalar arithmetic
  requires_program: NLAlib.SpectralBisection.RelativeAutomatic.adaptiveScalar
  library_model:
    declaration: NLAlib.Ops.StdModel
    program: NLAlib.SpectralBisection.RelativeAutomatic.adaptiveScalar
    check: NLAlib.SpectralBisection.RelativeAutomatic.adaptiveScalar_stdCalls
  operation_signature:
  - ScalarOp
  - CmpTst
  - IndexOp
  - IdxTst
  - SampleOp
  - Bookkeeping
- id: supplied-kernels
  analyses: [hermitian-spectral-bisection/shah-eigh]
  aliases:
  - float-machine
  title: Adversarial relative real scalar arithmetic with supplied matrix kernels
  custom_model: true
  requires_program: NLAlib.SpectralBisection.RelativeAutomatic.adaptiveDense
  operation_signature:
  - ScalarOp
  - CmpTst
  - IndexOp
  - IdxTst
  - SampleOp
  - Bookkeeping
  - MatrixOp
---

::: implementation
schema: implementation/v1
id: counted-diagonalization-automatic
label: Main theorem
title: Relative accuracy of automatic diagonalization
procedure:
  input:
  - name: $\mathbf A$
    type: Stored Hermitian matrix in $\mathbb C^{n\times n}$, $n\ge2$. Each entry occupies two real cells.
  - name: $\varepsilon,\delta$
    type: Relative accuracy $\varepsilon$ and permitted failure probability $\delta$, both in $(0,1]$.
  - name: Randomness
    type: The routine reads stored samples from tape $\tau$ to form random shifts and complex Gaussian sketches.
  output:
  - name: $\mathbf Q,\mathbf d$
    type: On return, an $n\times n$ complex basis matrix and $n$ real eigenvalue estimates.
  algorithm: |-
    1. For each request $x\in\{\varepsilon,\delta\}$, initialize $y=x$ and double $y$ in the selected arithmetic while $y<1$. Let $i,j$ be the respective numbers of doublings. Pass $2i,2j$ as the two integer search limits.
    2. Estimate the Frobenius norm of $\mathbf A$, obtaining $z$. If $z=0$, return $\mathbf I$ and the zero vector.
    3. Double $z$ twice in the selected arithmetic to obtain $s$. Divide each real and imaginary component of $\mathbf A$ by $s$, preserving its sign.
    4. Compute the inner accuracy target $\min\{2^{-16},\varepsilon/[64(\sqrt n+1)]\}$, sign threshold, bisection depth and Newton–Schulz iteration limit in scalar arithmetic. Each logarithm search doubles from one and permits $32(n+2i+2j+16)$ doublings. An exhausted search can fail.
    5. Apply unit-radius spectral bisection to the normalized matrix, using the computed limits and the sample tape. Return its basis and multiply its eigenvalue estimates by $s$.
result:
  assumptions: |-
    Fix a stored Hermitian matrix $\mathbf A\in\mathbb C^{n\times n}$, $n\ge2$, a relative accuracy $0<\varepsilon\le1$, and a failure probability bound $0<\delta\le1$. At each reached node of order $k$, conditional on the incoming state, the tape supplies rounded versions of three independent draws: a uniform seed on $[-1,1]$ and two standard complex Gaussian sketches, each stored with relative spectral-norm error at most $2\sqrt{k}\,c_Nu$. Suppose the arithmetic satisfies the conditions below. For $u>0$, assume
    $$\log_2(1/u)\ge 86+4\log_2(1/\varepsilon)+3\log_2(1/\delta)+9\log_2(2n+4L+72)+\log_2 K,$$
    where $L=\log_2(1/(\varepsilon\delta))$, $K=1+24(n+1)^2+48n^2+\sqrt n\,(c_N+1)$, and $c_N\ge0$ is the sketch perturbation coefficient.
  accuracy: |-
    Then, with probability at least $1-\delta$ over the input tape, the program returns $\mathbf Q\in\mathbb C^{n\times n}$ and $\mathbf d\in\mathbb R^n$ with
    $$\|\mathbf A-\mathbf Q\operatorname{diag}(\mathbf d)\mathbf Q^{\mathsf H}\|_2\le\varepsilon\|\mathbf A\|_2,\qquad 1-\varepsilon/3\le\sigma_i(\mathbf Q)\le1+\varepsilon/3\quad(1\le i\le n).$$
  precision_conditions: |-
    **Input tape law.** At a node of order $k$, the ideal uniform seed $v\sim\mathrm{Unif}[-1,1]$ and the two ideal sketches are mutually independent and independent of the incoming node state. Each ideal sketch $\mathbf G$ has independent entries $(g+ih)/\sqrt{2}$ with $g,h\sim\mathcal N(0,1)$ independent. For either side, the $k\times k$ sketch $\widehat{\mathbf G}$ formed from the stored tape words satisfies
    $$\|\widehat{\mathbf G}-\mathbf G\|_2\le 2\sqrt{k}\,c_N u\,\|\mathbf G\|_2.$$
    A sufficient entrywise condition is $|\widehat G_{ij}-G_{ij}|\le c_Nu|G_{ij}|$. The errors may be correlated across the entire sketch. At each path, the possible incoming node states form a countable set, and the event of reaching each state is measurable. The tape law applies to each deterministic unit-radius solver configuration of this order.

    **Uniform shifts.** The stored uniform seed is $r_U(v)$ for a fixed measurable map of countable range. At scale $s\ge0$, the computed shift $x$ satisfies $|x|\le s$ and $|x-sv|\le us$.

    **Arithmetic.** Scalar arithmetic has relative error at most $u$ and exact integer literals through $\max(n,4)$.
models:
  classical-dense:
    contract:
      model_note: Matrix products use classical multiplication. Full QR applies Givens rotations. Both execute as scalar
        routines.
    procedure:
      algorithm_sources:
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.adaptiveScalar
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.schedule
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.requestDriver
    work:
      cost: For a completed run at fixed $\varepsilon,\delta$, this is $O(n^3\log^2 n)$ ops. The scalar total includes
        matrix multiplication and QR. The breakdown gives separate sampling counts and exact counts for individual phases.
      operations:
      - name: Total work
        total: true
        count: $O\!\left(n^3\log_2\!\frac{n}{\varepsilon}\;\log_2\!\frac{n+\log_2(1/\varepsilon)}{\delta}\right)$
        unit: ops
        guarantee: A whole-program upper bound for a returning execution.
        operations:
        - name: Real scalar arithmetic with indices
          count: Included in joint instruction bound
          guarantee: Part of the joint instruction budget.
          operations:
          - name: Relative real scalar arithmetic
            count: Included in joint instruction bound
            guarantee: Part of the joint instruction budget.
            operations:
            - name: Arithmetic
              count: Included in joint instruction bound
              guarantee: Part of the joint instruction budget.
              primitive_family: ScalarOp
              phase_counts:
                addition: Request searches use $i+j$ additions. A completed nonzero parameter schedule uses $12+h$, where
                  $h$ counts its five searches’ doublings. Each classical complex product of shapes $l\times m$ and $m\times
                  r$ uses $4lmr$ more. One completed square of order $k$ uses at most $2k^2(k+1)$ more.
                subtraction: A completed nonzero parameter schedule uses 2 subtractions. Each classical complex product
                  of shapes $l\times m$ and $m\times r$ uses $2lmr$ more. One completed square of order $k$ uses at most
                  $k^2(k+1)$ more.
                division: A completed nonzero parameter schedule uses 6 divisions.
                square-root: A completed nonzero parameter schedule uses 5 square roots.
                multiplication: A completed nonzero parameter schedule uses 21 multiplications. Each classical complex
                  product of shapes $l\times m$ and $m\times r$ uses $8lmr$ more. One completed square of order $k$ uses
                  at most $4k^2(k+1)$ more.
            - name: Comparisons
              count: Included in joint instruction bound
              guarantee: Part of the joint instruction budget.
              primitive_family: CmpTst
              phase_counts:
                less-than: The two request searches make $i+j+2$ comparisons, including both final stopping tests.
          - name: Index operations
            count: Included in joint instruction bound
            guarantee: Part of the joint instruction budget.
            primitive_family: IndexOp
            unused_primitives:
            - index-copy
          - name: Index queries
            count: Included in joint instruction bound
            guarantee: Part of the joint instruction budget.
            primitive_family: IdxTst
        - name: Sampling
          count: $O(n^2\log_2(n/\varepsilon))$ ops
          guarantee: Each downward level reads both batches. The zero branch skips all levels.
          operations:
          - name: Uniform draws
            primitive: uniform-draws
            count: $O(n\log_2(n/\varepsilon))$ draws
            contract: true
            guarantee: Read one uniform sample word.
            phase_count: Exactly $n$ draws per downward level.
          - name: Gaussian draws
            primitive: gaussian-draws
            count: $O(n^2\log_2(n/\varepsilon))$ draws
            contract: true
            guarantee: Read one stored word from the Gaussian stream.
            phase_count: Exactly $4n^2$ word reads from the Gaussian stream per downward level.
          - name: Other tape draws
            primitive: tape-draw
            count: $0$
            unit: ops
            contract: true
            unused: true
            guarantee: Absent from the program.
        - name: Control and bookkeeping
          count: Included in joint instruction bound
          guarantee: Part of the joint instruction budget.
          primitive_family: Bookkeeping
      work_breakdown_note: |-
        The two request searches and the call into the solver cost exactly $58+13(i+j)$ ops, where $i,j$ are their numbers of doublings. This includes $i+j$ real additions and $i+j+2$ stopping and continuation comparisons. For $a=\lceil\log_2(1/\varepsilon)\rceil$ and $b=\lceil\log_2(1/\delta)\rceil$, the returned capacities satisfy $2i\le4a$ and $2j\le4b$. These searches also run on the zero branch.

        On the nonzero branch, one completed parameter schedule uses 2 real subtractions, 6 divisions, 5 square roots and 21 multiplications. It uses $12+h$ additions, where $h$ is the total number of doublings across its five searches. The zero branch skips the schedule. Each completed scalar-linked product of shapes $l\times m$ and $m\times r$ adds $2lmr$ real subtractions, $4lmr$ real additions and $8lmr$ real multiplications.

        Put $A_*=4a$, $B_*=4b$. For a completed run assume exact integer literals through $\max(n,4)$ and $[32(n+A_*+B_*+16)+10]u\le1/64$. Write $D=A_*+\lceil\log_2(n+1)\rceil+34$ for the depth bound and $C=2B_*+7\lceil\log_2(n+A_*+B_*+16)\rceil+54$ for the step bound. The driver outside bisection costs at most $H=58+26(a+b)+158n^2+2110n+2080(A_*+B_*)+34237$ ops, including the request searches and zero-branch initialization. At each depth the active orders sum to at most $n$.

        $H+1{,}020{,}000(n+1)^3(D+1)(C+1)$ bounds all instructions together. The cubic factor follows from $\sum_i j_i^3\le n^3$ for the active block orders $j_i$. Other scalar and control costs share the instruction bound.
    space:
      peak_memory: $O\!\left(n^2[n+\log_2(1/\varepsilon)]\right)$ cells
      storage:
      - name: Resident input and output buffers
        count: $4n^2+O(n)$ cells
        details: The input and basis matrices each occupy two real cells per entry. The remaining buffers hold the eigenvalue
          vector and two request words.
      - name: Peak program scratch
        count: $O\!\left(n^2[n+\log_2(1/\varepsilon)]\right)$ cells
        details: Each request search uses two scratch cells. The searches run in sequence and release both cells before
          the solver reserves its workspace.
    evidence:
      cost_sources:
      - decl:NLAlib.Ops.PairMatrix.hermitianSquare_scalarCalls_le
      - decl:NLAlib.SpectralBisection.downwardPass
      - decl:NLAlib.SpectralBisection.downPrepare_writes
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.adaptiveScalar_resources
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.adaptiveScalar_allOps
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.adaptiveScalar_count_eq_zero
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.requestSetup_work
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.resident_cells
    result:
      parameter_definitions: '**Scalar kernels.** The precision bound uses $24(n+1)^2$ for classical multiplication and
        its completed Hermitian square, and $48n^2$ for Givens QR.'
      precision_bound: |-
        A sharper sufficient condition for $u>0$ is
        $$\log_2(1/u)\ge A+B/2+6\lceil\log_2(2n+A+B+64)\rceil+74+\log_2(KS^3/\delta).$$
        Here $A=4\lceil\log_2(1/\varepsilon)\rceil$, $B=4\lceil\log_2(1/\delta)\rceil$ and $S=n+A+B+16$.

        For the scalar kernels, $K=1+24(n+1)^2+48n^2+\sqrt n\,(c_N+1)$.
      sources:
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.adaptiveScalar_sketchTape
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.precisionBits_le_log_request
      - decl:NLAlib.classicalProductCoefficient_le
      - decl:NLAlib.Ops.StdModel.isMatMulErr_classical
      - decl:NLAlib.RectangularGivensQR.errorCoefficient_le
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.precisionBits
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.ParameterPrecision
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.ParameterPrecision.crossings
      - decl:NLAlib.SpectralBisection.HasSketchTapeLaw
      - decl:NLAlib.EighSketchCoupling
      - decl:NLAlib.specNorm_sub_sketch_le_of_entrywise
      corollary:
        title: Zero input
        statement: For $\varepsilon,\delta>0$, exact literal one and $(2n^2+2)u\le1/2$, the program on a zero matrix
          returns $\mathbf I$ and zero eigenvalues on every tape, using no draws.
        source: decl:NLAlib.SpectralBisection.RelativeAutomatic.adaptiveScalar_zero
  supplied-kernels:
    contract:
      model_note: Real scalar arithmetic and tape access are extended with supplied dense matrix operations whose prices
        depend on their call dimensions.
      model_definition:
        description: |-
          [Relative real scalar arithmetic with indices](/explore/operation-models/scalar-index/#scalar-index-relative) includes exact comparisons and index queries. Unit roundoff is $u\ge0$. For an arithmetic target $t$, $|\widehat t-t|\le u|t|$ for literals, addition, subtraction, multiplication, nonzero division and nonnegative square roots. Negation and copy are exact. Draws read the indicated tape stream. Scalar operations, tape reads, index operations, queries and control instructions each cost one op.

          The matrix operations come from the [library matrix operation family](/explore/library/declarations/NLAlib.Ops.MatrixOp/). The linked program can call matrix multiplication, Hermitian square and full QR. Its structural check covers both searches and all branches. LU and Cholesky are outside its instruction signature. In this theorem the Hermitian-square opcode evaluates the supplied product on two copies of the iterate. The stopping test and the next step use its strict upper triangle and real diagonal.
        operations:
        - name: Matrix multiplication
          price: $T_{\rm MM}(l,m,r)$ ops
          guarantee: Inputs of shape $l\times m$ and $m\times r$ produce one $l\times r$ stored product. Write $j=\max(l,m,r)$
            and $v=\|\mathbf X\|_2\|\mathbf Y\|_2$. For $v\le\Omega$, the stored product satisfies $\|\widehat{\mathbf
            P}-\mathbf X\mathbf Y\|_2\le\mu_M(j)uv$.
        - name: Hermitian square
          price: $T_{\rm sq}(k)$ ops
          guarantee: For Hermitian $\mathbf X$ of order $k$ with $\|\mathbf X\|_2^2\le\Omega$, completing the returned
            upper triangle gives $\mathbf C=\mathbf C^{\mathsf H}$ with $\|\mathbf C-\mathbf X^2\|_2\le\mu_M(k)u\|\mathbf
            X\|_2^2$.
        - name: Full QR
          price: $T_{\rm QR}(m,r)$ ops
          guarantee: For every $\mathbf B\in\mathbb C^{m\times r}$ with $\|\mathbf B\|_2\le\Omega$, full QR returns $\widehat{\mathbf
            Q}\in\mathbb C^{m\times m}$ and upper trapezoidal $\widehat{\mathbf R}\in\mathbb C^{m\times r}$. With $j=\max(m,r)$
            and $e=\mu_Q(j)u$, some unitary $\mathbf U$ satisfies $\|\mathbf B-\mathbf U\widehat{\mathbf R}\|_2\le e\|\mathbf
            B\|_2$ and $\|\widehat{\mathbf Q}-\mathbf U\|_2\le e$.
        - name: Right triangular solve
          price: $T_{\rm TRSM}(m,r)$ ops
          guarantee: Given an $m\times r$ right-hand side $\mathbf B$ and a nonsingular upper triangular $r\times r$
            factor $\mathbf R$, the operation returns an $m\times r$ solution approximation and a status word for $\mathbf
            X\mathbf R=\mathbf B$. Shah makes zero calls, so its theorem imposes no accuracy condition on this operation.
    procedure:
      algorithm_sources:
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.adaptiveDense
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.requestDriver
    work:
      cost: For a completed run, $T(j)$ bounds one kernel call of largest dimension $j$, with $T$ nondecreasing and $T(i)+T(j)\le
        T(i+j)$.
      operations:
      - name: Total work
        total: true
        count: $O\!\left([n^2+T(n)]\log_2\!\frac{n}{\varepsilon}\;\log_2\!\frac{n+\log_2(1/\varepsilon)}{\delta}\right)$
        unit: ops
        guarantee: A whole-program upper bound for a returning execution.
        operations:
        - name: Supplied matrix kernels
          count: $O\!\left(T(n)\log_2\!\frac{n}{\varepsilon}\;\log_2\!\frac{n+\log_2(1/\varepsilon)}{\delta}\right)$
            ops
          guarantee: Combined dimension-weighted kernel budget.
          operations:
          - name: Matrix multiplication
            primitive: matrix-multiply
            count: Included in the joint kernel budget
            contract: true
            guarantee: Matrix multiplication
            calls:
              shape: $(l,m,r)$
              multiplicity: $N_o(\mathbf s)$ calls at shape $\mathbf s$
              price: $T_{\rm MM}(l,m,r)$ ops
              aggregate_work: $\sum_{l,m,r}N_{\rm MM}(l,m,r)T_{\rm MM}(l,m,r)$ ops
          - name: Hermitian square
            primitive: hermitian-square
            count: Included in the joint kernel budget
            contract: true
            guarantee: Hermitian square
            calls:
              shape: Order $k$
              multiplicity: $N_{\rm sq}(k)$ calls, one per stopping test on an order-$k$ iterate
              price: $T_{\rm sq}(k)$ ops
              aggregate_work: $\sum_k N_{\rm sq}(k)T_{\rm sq}(k)$ ops
          - name: Full QR
            primitive: full-qr
            count: $O(T(n)\log_2(n/\varepsilon))$ ops
            contract: true
            guarantee: Full QR
            calls:
              shape: $(k,k)$
              multiplicity: $2s_k$ calls, where $s_k$ counts two-child splits of order $k$
              price: $T_{\rm QR}(m,r)$ ops
              aggregate_work: $2\sum_k s_k T_{\rm QR}(k,k)$ ops
          - name: Right triangular solve
            primitive: right-upper-triangular-solve
            count: $0$
            unit: ops
            unused: true
            contract: true
            guarantee: The linked program contains no triangular-solve instruction.
            calls:
              shape: $(m,r)$
              multiplicity: Zero at every shape
              price: $T_{\rm TRSM}(m,r)$ ops
              aggregate_work: $0$ ops
        - name: Nonkernel instructions
          count: $O\!\left(n^2\log_2\!\frac{n}{\varepsilon}\;\log_2\!\frac{n+\log_2(1/\varepsilon)}{\delta}\right)$ ops
          guarantee: Joint bound for the following instruction families.
          operations:
          - name: Real scalar arithmetic with indices
            count: Included in joint instruction bound
            guarantee: Part of the joint instruction budget.
            operations:
            - name: Relative real scalar arithmetic
              count: Included in joint instruction bound
              guarantee: Part of the joint instruction budget.
              operations:
              - name: Arithmetic
                count: Included in joint instruction bound
                guarantee: Part of the joint instruction budget.
                primitive_family: ScalarOp
                phase_counts:
                  addition: Request searches use $i+j$ additions. A completed nonzero parameter schedule uses $12+h$,
                    where $h$ counts its five searches’ doublings.
                  subtraction: A completed nonzero parameter schedule uses 2 subtractions.
                  division: A completed nonzero parameter schedule uses 6 divisions.
                  square-root: A completed nonzero parameter schedule uses 5 square roots.
                  multiplication: A completed nonzero parameter schedule uses 21 multiplications.
              - name: Comparisons
                count: Included in joint instruction bound
                guarantee: Part of the joint instruction budget.
                primitive_family: CmpTst
                phase_counts:
                  less-than: The two request searches make $i+j+2$ comparisons, including both final stopping tests.
            - name: Index operations
              count: Included in joint instruction bound
              guarantee: Part of the joint instruction budget.
              primitive_family: IndexOp
              unused_primitives:
              - index-copy
            - name: Index queries
              count: Included in joint instruction bound
              guarantee: Part of the joint instruction budget.
              primitive_family: IdxTst
          - name: Sampling
            count: $O(n^2\log_2(n/\varepsilon))$ ops
            guarantee: Each downward level reads both batches. The zero branch skips all levels.
            operations:
            - name: Uniform draws
              primitive: uniform-draws
              count: $O(n\log_2(n/\varepsilon))$ draws
              contract: true
              guarantee: Read one uniform sample word.
              phase_count: Exactly $n$ draws per downward level.
            - name: Gaussian draws
              primitive: gaussian-draws
              count: $O(n^2\log_2(n/\varepsilon))$ draws
              contract: true
              guarantee: Read one stored word from the Gaussian stream.
              phase_count: Exactly $4n^2$ word reads from the Gaussian stream per downward level.
            - name: Other tape draws
              primitive: tape-draw
              count: $0$
              unit: ops
              contract: true
              unused: true
              guarantee: Absent from the program.
          - name: Control and bookkeeping
            count: Included in joint instruction bound
            guarantee: Part of the joint instruction budget.
            primitive_family: Bookkeeping
      work_breakdown_note: |-
        The two request searches and the call into the solver cost exactly $58+13(i+j)$ ops, where $i,j$ are their numbers of doublings. This includes $i+j$ real additions and $i+j+2$ stopping and continuation comparisons. For $a=\lceil\log_2(1/\varepsilon)\rceil$ and $b=\lceil\log_2(1/\delta)\rceil$, the returned capacities satisfy $2i\le4a$ and $2j\le4b$. These searches also run on the zero branch.

        On the nonzero branch, one completed parameter schedule uses 2 real subtractions, 6 divisions, 5 square roots and 21 multiplications. It uses $12+h$ additions, where $h$ is the total number of doublings across its five searches. The zero branch skips the schedule.

        Put $A_*=4a$, $B_*=4b$. For a completed run assume exact integer literals through $\max(n,4)$ and $[32(n+A_*+B_*+16)+10]u\le1/64$. Write $D=A_*+\lceil\log_2(n+1)\rceil+34$ for the depth bound and $C=2B_*+7\lceil\log_2(n+A_*+B_*+16)\rceil+54$ for the step bound. The driver outside bisection costs at most $H=58+26(a+b)+158n^2+2110n+2080(A_*+B_*)+34237$ ops, including the request searches and zero-branch initialization. At each depth the active orders sum to at most $n$.

        $H+10^6(n+1)^2(D+1)(C+1)$ bounds all nonkernel instructions. The kernel budget is $(D+1)(2C+11)T(n)$. The two budgets add. Each two-child split of order $k$ uses two square QRs. Superadditivity bounds their combined price by $2T(n)$ per level. One-child nodes use no QR. Other scalar and control costs share the instruction bound.
    space:
      peak_memory: $O\!\left(n^2[n+\log_2(1/\varepsilon)]\right)+E(n)$ cells
      storage:
      - name: Resident input and output buffers
        count: $4n^2+O(n)$ cells
        details: The input and basis matrices each occupy two real cells per entry. The remaining buffers hold the eigenvalue
          vector and two request words.
      - name: Peak program scratch
        count: $O\!\left(n^2[n+\log_2(1/\varepsilon)]\right)$ cells
        details: Each request search uses two scratch cells. The searches run in sequence and release both cells before
          the solver reserves its workspace.
      - name: Supplied kernel workspace
        count: $\le E(n)$ cells
        details: $E(n)$ is the largest supplied workspace for one compatible multiplication, Hermitian square, or full
          QR with all dimensions at most $n$.
    evidence:
      cost_sources:
      - decl:NLAlib.SpectralBisection.sign_kernelWork_le
      - decl:NLAlib.SpectralBisection.downwardPass
      - decl:NLAlib.SpectralBisection.downPrepare_writes
      - decl:NLAlib.SpectralBisection.split
      - decl:NLAlib.SpectralBisection.deflate
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.adaptiveDense_resources
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.adaptiveDense_allOps
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.adaptiveDense_count_eq_zero
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.adaptiveDense_trsm_count_eq_zero
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.requestSetup_work
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.resident_cells
    result:
      assumptions: |-
        Fix a stored Hermitian matrix $\mathbf A\in\mathbb C^{n\times n}$, $n\ge2$, a relative accuracy $0<\varepsilon\le1$, and a failure probability bound $0<\delta\le1$. At each reached node of order $k$, conditional on the incoming state, the tape supplies rounded versions of three independent draws: a uniform seed on $[-1,1]$ and two standard complex Gaussian sketches, each stored with relative spectral-norm error at most $2\sqrt{k}\,c_Nu$. Suppose the arithmetic and supplied matrix kernels satisfy the conditions below. For $u>0$, assume
        $$\log_2(1/u)\ge 86+4\log_2(1/\varepsilon)+3\log_2(1/\delta)+9\log_2(2n+4L+72)+\log_2 K,$$
        where $L=\log_2(1/(\varepsilon\delta))$ and $K=1+\mu_M(n)+\mu_Q(n)+\sqrt n\,(c_N+1)$ combines the supplied kernel and sketch perturbation coefficients.
      parameter_definitions: |-
        **Kernel range.** Put $a=\lceil\log_2(1/\varepsilon)\rceil$ and $L=n+4a+32$. The kernel error bounds hold through $\Omega\ge16(2+n+2L+2\sqrt{2n}+\sqrt{\log(96n^2/\delta)})$.

        **Matrix products.** For $v=\|\mathbf X\|_2\|\mathbf Y\|_2\le\Omega$, require $\|\widehat{\mathbf P}-\mathbf X\mathbf Y\|_2\le\mu_M(j)uv$, where $j$ is the largest operand dimension. For a Hermitian input $\mathbf X$, let $\mathbf C$ be the Hermitian completion of the computed square (copy its strict upper triangle, conjugate it into the lower triangle, and take the real diagonal). For $\|\mathbf X\|_2^2\le\Omega$, require $\|\mathbf C-\mathbf X^2\|_2\le\mu_M(j)u\|\mathbf X\|_2^2$.

        **Full QR.** For every $\mathbf B\in\mathbb C^{m\times r}$ with $\|\mathbf B\|_2\le\Omega$, full QR returns
        $\widehat{\mathbf Q}\in\mathbb C^{m\times m}$ and upper trapezoidal $\widehat{\mathbf R}\in\mathbb C^{m\times r}$. With $j=\max(m,r)$ and
        $e=\mu_Q(j)u$, some unitary $\mathbf U$ satisfies $\|\mathbf B-\mathbf U\widehat{\mathbf R}\|_2\le e\|\mathbf B\|_2$ and $\|\widehat{\mathbf
        Q}-\mathbf U\|_2\le e$.
      precision_bound: |-
        A sharper sufficient condition for $u>0$ is
        $$\log_2(1/u)\ge A+B/2+6\lceil\log_2(2n+A+B+64)\rceil+74+\log_2(KS^3/\delta).$$
        Here $A=4\lceil\log_2(1/\varepsilon)\rceil$, $B=4\lceil\log_2(1/\delta)\rceil$ and $S=n+A+B+16$.

        For the supplied kernels, $K=1+\mu_M(n)+\mu_Q(n)+\sqrt n\,(c_N+1)$, where $\mu_M,\mu_Q$ are nonnegative, nondecreasing kernel error coefficients and $c_N\ge0$.
      sources:
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.adaptiveDense_sketchTape
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.precisionBits_le_log_request
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.precisionBits
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.ParameterPrecision
      - decl:NLAlib.SpectralBisection.RelativeAutomatic.ParameterPrecision.crossings
      - decl:NLAlib.SpectralBisection.HasSketchTapeLaw
      - decl:NLAlib.EighSketchCoupling
      - decl:NLAlib.specNorm_sub_sketch_le_of_entrywise
      corollary:
        title: Zero input
        statement: For $\varepsilon,\delta>0$, exact literal one and $(2n^2+2)u\le1/2$, the program on a zero matrix
          returns $\mathbf I$ and zero eigenvalues on every tape, using no draws.
        source: decl:NLAlib.SpectralBisection.RelativeAutomatic.adaptiveDense_zero
::: end-implementation

## @analysis Comparison with Shah’s theorem

For fixed admissible failure probability and polynomial kernel error coefficients, Shah’s supplied-radius theorem gives $\log_2(1/\varepsilon)+O(\log n+\log\log(1/\varepsilon))$ sufficient bits. For the automatic scalar routine, fix $\delta,c_N$ and write $L=\log_2(1/\varepsilon)$. Its sharper proved condition gives $4L+O(\log n+\log(1+L))$ sufficient bits. The factor four comes from the request bound $A=4\lceil L\rceil$ in the precision proof. [Shah, Theorem 4.2](https://arxiv.org/html/2408.09880v1#S4.Thmtheorem4.2)
