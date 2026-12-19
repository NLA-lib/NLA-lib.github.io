---
uid: cec4f3b4-d43c-40ad-b55e-f9bbaca6b552
kind: implementation
id: colbrook-schur
algorithm: complex-schur-spectral-subdivision
title: Colbrook’s randomized complex Schur solver
summary: Compute a complex Schur factorization of a stored matrix using a perturbed grid and Newton sign iterations, with supplied dense kernels or scalar arithmetic.
status: ready
sections_collapsed: true
library_algorithm: spectral-subdivision
library_results: false
result_ids:
- spectral-subdivision-checked-output
- spectral-subdivision-scheduled-work
- spectral-subdivision-cubic-work
arithmetic_models:
- id: dense-ops
  analyses: [complex-schur-spectral-subdivision/bounds]
  guarantees: >-
    Scalar operations obey the adversarial relative-error model. Matrix multiplication, full QR and checked right triangular solve have dimension-dependent accuracy, work and scratch contracts.
  title: Adversarial relative real scalar arithmetic with supplied matrix kernels
  custom_model: true
- id: scalar-linked
  analyses: [complex-schur-spectral-subdivision/bounds]
  guarantees: >-
    Complex products, Givens QR and right triangular solves expand to scalar operations. The work model charges one op per scalar, index, sampling, query and control instruction.
  title: Adversarial relative real scalar arithmetic
  library_model:
    declaration: NLAlib.Ops.StdModel
    program: NLAlib.SpectralSubdivision.scalarSchurProgram
    check: NLAlib.SpectralSubdivision.scalarSchurProgram_stdCalls
  requires_program: NLAlib.SpectralSubdivision.scalarSchurProgram
implementation_declarations:
- NLAlib.SpectralSubdivision.schurProgram
uses:
- matrix-sign-newton
theory:
- random-sampling-models
source_guides:
- docs/algorithms/Logarithmic-Precision-Schur.md
search_aliases:
- Colbrook finite precision Schur
- logarithmic precision Schur decomposition
---

Colbrook’s Schur routine adds a Gaussian perturbation and draws two offsets for a grid in the complex plane. At each level, it splits active diagonal blocks with vertical or horizontal cuts. For each cut, the [Newton iteration for the matrix sign](/explore/algorithms/matrix-sign-newton/) uses the inverse-average update $\mathbf Y\gets(\mathbf Y+\mathbf Y^{-1})/2$. From the resulting sign approximation, the routine forms $\mathbf P=(\mathbf I-\mathbf Y)/2$ and estimates the selected dimension from its trace. For a nontrivial split, the routine applies the projector to a Gaussian sketch and uses QR to construct the change of basis. [Colbrook, Algorithm 1](https://arxiv.org/html/2611.29923v1#S7)

The counted routine takes the stored matrix, the two scale words and both iteration caps. Its scalar and supplied-kernel variants use the same subdivision. The unit-radius probability theorem specifies one choice of these inputs.

::: implementation
schema: implementation/v1
id: checked-subdivision
label: Main theorem
title: Complex Schur factorization by spectral subdivision
procedure:
  algorithm: |-
    Begin the subdivision with the stored input in $\mathbf S$ and set $\mathbf Q\gets\mathbf I$. On a successful exit, write $\mathbf Q,\mathbf S$ to the output buffers and set the status to zero.

    1. If $n=1$, return immediately. Otherwise draw $2n^2$ standard real Gaussian samples in column-major pairs. Multiply each component by $\sqrt{1/2}$, then by $\gamma/\sqrt n$, and add it to the matching component of $\mathbf{S}$. Draw two independent unit uniforms $u_1,u_2$. Start with the full block centered at $(gu_1,gu_2)$ and half-width four on each axis.
    2. For levels $d=0,\ldots,L-1$, use the real axis when $d$ is even and the imaginary axis when $d$ is odd. Halve that axis's half-width to obtain $h$. Set $\mathbf{B}\gets\mathbf{I}$. Snapshot the current blocks and process their nonsingletons in decreasing order, breaking size ties by larger starting row.
       1. For each such diagonal block $\mathbf{D}$ of order $m$ with center coordinate $s$, perform the following split.
          1. Set $\mathbf{Y}\gets\mathbf{D}-s\mathbf{I}$ for a real cut or $\mathbf{Y}\gets-i\mathbf{D}-s\mathbf{I}$ for an imaginary cut.
          2. Repeat $c$ times. Compute $(\mathbf{U},\mathbf{F})\gets\operatorname{qr}(\mathbf{Y})$. Call the checked right triangular solve for $\mathbf{X}\mathbf{F}=\mathbf{I}$ and take the failure exit on a nonzero status. Set $\mathbf{Y}\gets(\mathbf{Y}+\operatorname{mul}(\mathbf{X},\mathbf{U}^{\mathsf{H}}))/2$.
          3. Form $\mathbf{P}\gets(\mathbf{I}-\mathbf{Y})/2$. Sum the real diagonal entries. Scan $r=0,\ldots,m$, retaining the last $r$ whose computed trace difference lies between the stored values of $-1/3$ and $1/3$. Take the failure exit if none passes.
          4. If $0<r<m$, draw $2mr$ Gaussian words as an $m\times r$ complex sketch $\mathbf{G}$. Compute $\operatorname{qr}(\operatorname{mul}(\mathbf{P},\mathbf{G}))$ and copy its full $m\times m$ basis into the corresponding diagonal block of $\mathbf{B}$. For $r=0$ or $r=m$ keep the identity there. Record the nonempty children in row order, with sizes $r,m-r$, coordinates $s-h,s+h$, and the other coordinate inherited.
       2. After processing the snapshot, set $\mathbf{S}\gets\operatorname{mul}(\operatorname{mul}(\mathbf{B}^{\mathsf{H}},\mathbf{S}),\mathbf{B})$ and $\mathbf{Q}\gets\operatorname{mul}(\mathbf{Q},\mathbf{B})$. Zero entries below each new diagonal block. If all blocks are singletons, take the successful exit.
    3. On failure or an unresolved partition after $L$ levels, the inner program writes $(\mathbf{I},\mathbf{0},1)$ to its two factor buffers and status word.
  algorithm_sources:
  - decl:NLAlib.SpectralSubdivision.schurProgram
  - decl:NLAlib.SpectralSubdivision.splitBlock
  - decl:NLAlib.SpectralSubdivision.inverseStep
  - decl:NLAlib.SmallEig.ginibrePerturb
models:
  dense-ops:
    procedure:
      input: &id001
      - name: $\mathbf A$
        type: Stored complex $n\times n$ matrix, $n\ge1$, in column-major real and imaginary pairs.
      - name: $\gamma,g$
        type: Stored Gaussian perturbation amplitude and grid spacing.
      - name: $L,c$
        type: Nonnegative integer caps on subdivision levels and Newton steps per cut.
      - name: $\tau$
        type: Sample tape for real Gaussian components and uniform grid offsets.
      output: &id002
      - name: $\mathbf Q,\mathbf T$
        type: Two complex $n\times n$ factor buffers.
      - name: $f$
        type: Status word, zero on success and one on fallback. Fallback writes $(\mathbf I,\mathbf 0)$.
      algorithm_sources:
      - decl:NLAlib.SpectralSubdivision.schurProgram
      - decl:NLAlib.SpectralSubdivision.runTyped
    work:
      cost: For free caps the overhead is $O(n^2+n^3L(c+1))$. Write $N_K(\mathbf d)$ for the number of completed calls
        of kernel $K$ at dimension tuple $\mathbf d$ and $t_K(\mathbf d)$ for its price in ops. Then $W_{\rm kernels}=\sum_{K,\mathbf
        d}N_K(\mathbf d)t_K(\mathbf d)$. The breakdown's $b$-bounds specialize to the schedule $b=\lceil\log_2(64n/(\delta
        p))\rceil$, $L=204b$, $c=110b$ with cubic kernel prices.
      operation_measure: work
      operations:
      - name: Total work
        total: true
        count: $O(n^2+n^3L(c+1))+W_{\rm kernels}$
        unit: ops
        guarantee: |-
          For arbitrary kernel prices, add $W_{\rm kernels}$ to at most
          $$Lc(97n^3+15n^2+115n)+L(279n^3+242n^2+613n+198)+166n^2+29n+243$$
          other ops. With $t_K(\mathbf d)\le\kappa(1+\max(\mathbf d)^3)$, $\kappa\ge1$, a size-ranked analysis bounds the **whole** run by $\kappa[ Lc(300n^3+978n^2+117n)+L(194n^3+708n^2+612n+230)+166n^2+29n+243]$. Thus the scheduled cost is $O(\kappa n^3b^2)$.
        operations:
        - name: Matrix multiplication
          contract:
            if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
            present: On decoded inputs $\mathbf{A},\mathbf{B}$ with $t=\|\mathbf{A}\|_2\|\mathbf{B}\|_2\le\Omega$, the
              returned product $\mathbf{C}$ satisfies $\|\mathbf{C}-\mathbf{A}\mathbf{B}\|_2\le\mu(d)ut$, where $d$ is
              the largest operand dimension.
          primitive: matrix-multiply
          charge: kernel
          calls:
            shape: $a\times e$ by $e\times d$
            multiplicity: Across all sizes, at most $3nLc+6nL+6L$ calls. The ledger retains each $(a,e,d)$.
            price: $t_{\rm mul}(a,e,d)$ ops. The cubic specialization assumes $t_{\rm mul}(a,e,d)\le C_{\rm mul}(1+\max(a,e,d)^3)$.
            aggregate_work: $\sum_{a,e,d}N_{\rm mul}(a,e,d)t_{\rm mul}(a,e,d)$ ops.
          count: $O(n^3 b^2)$
          unit: ops
          guarantee: |-
            One product of $a\times e$ and $e\times d$ matrices costs at most $C_{\rm mul}(1+\max\{a,e,d\}^3)$ ops. A block of order $m$ uses up to $c$ square products during Newton iteration and one $m\times m$ by $m\times r$ product for an interior split. A completed level also uses three $n\times n$ products.

            Put $h=\lfloor n/2\rfloor$ and $k_j=\lfloor n/j\rfloor$. The $j$-th largest nonsingleton has $m\le k_j$, so there are at most $L[h(c+1)+3]$ calls. Since $\sum_{j=1}^{h}k_j^3\le2n^3$, their total work is at most $C_{\rm mul} L[(c+1)(h+2n^3)+3(1+n^3)]$. [Block-size bound](/explore/library/declarations/NLAlib.SpectralSubdivision.le_rankCap/)
        - name: Full QR
          contract:
            if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
            present: For an $m\times r$ input, let $\mathbf{A}$ denote the decoded input matrix and $(\mathbf{Q},\mathbf{R})$
              the decoded outputs of full QR. The computed basis $\mathbf{Q}$ is $m\times m$ and the factor $\mathbf{R}$
              is $m\times r$. Set $d=\max(m,r)$. If $\|\mathbf{A}\|_2\le\Omega$, then $\mathbf{R}$ is upper trapezoidal
              and there is a unitary matrix $\mathbf{U}$ such that $\|\mathbf{U}-\mathbf{Q}\|_2\le\mu(d)u$ and $\|\mathbf{A}-\mathbf{U}\mathbf{R}\|_2\le\mu(d)u\|\mathbf{A}\|_2$.
          primitive: full-qr
          charge: kernel
          calls:
            shape: $m\times r$ with $r\le m$, full $m\times m$ basis
            multiplicity: Across all sizes, at most $2nLc+6nL+2L$ calls. The ledger retains each $(m,r)$.
            price: $t_{\rm qr}(m,r)$ ops. The cubic specialization assumes $t_{\rm qr}(m,r)\le C_{\rm qr}(1+m^3)$.
            aggregate_work: $\sum_{m,r}N_{\rm qr}(m,r)t_{\rm qr}(m,r)$ ops.
          count: $O(n^3 b^2)$
          unit: ops
          guarantee: Full QR factors an $m\times r$ matrix into a square basis of order $m$ and a factor of the input
            shape. Here $r\le m$, so one factorization costs at most $C_{\rm qr}(1+m^3)$ ops. Each nonsingleton block
            uses at most $c$ square Newton factorizations and one sketch factorization with $1\le r<m$. At most $L\lfloor
            n/2\rfloor(c+1)$ calls occur. Summing the cubic rank caps at each level bounds total QR work by $C_{\rm qr}
            L(c+1)(\lfloor n/2\rfloor+2n^3)$.
        - if_declaration: NLAlib.Ops.matrixTrsmFn
          present:
            name: Right upper triangular solve
            contract:
              if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
              present: Let $\mathbf{R}$ be nonsingular and upper triangular, $\mathbf{B}$ the right-hand side and $a=\mu(d)u$
                at the largest operand dimension. If $\max(\|\mathbf{R}\|_2,\|\mathbf{B}\|_2,\|\mathbf{B}\|_2\|\mathbf{R}^{-1}\|_2)\le\Omega$
                and $a\|\mathbf{R}\|_2\|\mathbf{R}^{-1}\|_2\le1/2$, the solve returns status zero and $\|\mathbf{X}\mathbf{R}-\mathbf{B}\|_2\le
                a(\|\mathbf{X}\|_2\|\mathbf{R}\|_2+\|\mathbf{B}\|_2)$.
            primitive: right-upper-triangular-solve
            charge: kernel
            calls:
              shape: $m\times m$ triangle and $r\times m$ right-hand side
              multiplicity: Across all sizes, at most $2nLc+3nL+2L$ calls. The ledger retains each $(r,m)$.
              price: $t_{\rm trsm}(r,m)$ ops. The cubic specialization assumes $t_{\rm trsm}(r,m)\le C_{\rm trsm}(1+\max(r,m)^3)$.
              aggregate_work: $\sum_{r,m}N_{\rm trsm}(r,m)t_{\rm trsm}(r,m)$ ops.
            count: $O(n^3 b^2)$
            unit: ops
            guarantee: |-
              One call solves $\mathbf{X}\mathbf{F}=\mathbf{B}$ for $r$ right-hand sides of length $m$ at a price of at most $C_{\rm trsm}(1+\max(r,m)^3)$. At block order $m$, each Newton step makes one call with $r=m$. The status word signals success or a rejected solve.

              At most $Lc\lfloor n/2\rfloor$ calls occur. Summing the cubic block-size bounds gives total work at most $C_{\rm trsm}Lc(\lfloor n/2\rfloor+2n^3)$. [Accuracy contract](/explore/library/declarations/NLAlib.IsTrsmErr/)
        - if_declaration: NLAlib.Ops.matrixTrsmFn
          present:
            name: Direct scalar arithmetic
            charge: instructions
            count: $O(n^2 b^2)$
            unit: scalar operations
            guarantee: This row counts real-word arithmetic outside the three dense kernels. Initial perturbation, shifts,
              averaging and projector formation are charged here.
            operations:
            - name: Addition
              contract:
                if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
                present: For an exact result $t=x+y$, the returned scalar $z$ satisfies $|z-t|\le u|t|$.
              primitive: addition
              count: $O(n^2 b^2)$
              unit: flops
              guarantee: Newton averaging adds the two real components of each entry on each active block.
            - name: Subtraction
              contract:
                if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
                present: For an exact result $t=x-y$, the returned scalar $z$ satisfies $|z-t|\le u|t|$.
              primitive: subtraction
              count: $O(n^2 b)$
              unit: flops
              guarantee: Shifts and projector formation visit at most quadratically many entries per level. Rank tests
                also use subtraction.
            - name: Multiplication
              contract:
                if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
                present: For an exact result $t=xy$, the returned scalar $z$ satisfies $|z-t|\le u|t|$.
              primitive: multiplication
              count: $O(n^2 b^2)$
              unit: flops
              guarantee: Newton averaging rescales each real component after adding the inverse iterate. Initialization
                also scales the perturbation and grid.
            - name: Division
              contract:
                if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
                present: For an exact result $t=x/y$ for $y\ne0$, the returned scalar $z$ satisfies $|z-t|\le u|t|$.
              primitive: division
              count: $O(1)$
              unit: flops
              guarantee: Perturbation initialization computes the scale and the fraction one half. Pivot divisions belong
                to the triangular solve.
            - name: Negation
              contract:
                if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
                present: Returns the exact negative of the decoded operand.
              primitive: negation
              count: $O(n^2 b^2)$
              guarantee: Includes adjoints of the QR bases and the imaginary-axis shifts.
            - name: Square root
              contract:
                if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
                present: For an exact result $t=\sqrt x$ for $x\ge0$, the returned scalar $z$ satisfies $|z-t|\le u|t|$.
              primitive: square-root
              count: $O(1)$
              guarantee: Perturbation initialization takes two square roots when $n>1$.
          absent:
            name: Direct scalar arithmetic
            charge: instructions
            count: $O(n^3 b^2)$
            unit: scalar operations
            guarantee: Each direct add, subtract, multiply, divide, negate or square root costs one. The dense signature
              supplies multiplication and full QR. The Newton step solves $\mathbf{X}\mathbf{F}=\mathbf{I}$ by checked
              row substitution. This costs $O(m^3)$ real operations at block order $m$. Arithmetic inside multiplication
              and QR is charged in the two kernel rows.
            operations:
            - name: Addition
              contract:
                if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
                present: For an exact result $t=x+y$, the returned scalar $z$ satisfies $|z-t|\le u|t|$.
              primitive: addition
              count: $O(n^3 b^2)$
              unit: flops
              guarantee: Each row solve accumulates complex products. Additions also enter the perturbation and Newton
                averages.
            - name: Subtraction
              contract:
                if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
                present: For an exact result $t=x-y$, the returned scalar $z$ satisfies $|z-t|\le u|t|$.
              primitive: subtraction
              count: $O(n^3 b^2)$
              unit: flops
              guarantee: The row solves subtract the accumulated inner products. Shifts, projectors and rank tests also
                use subtraction.
            - name: Multiplication
              contract:
                if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
                present: For an exact result $t=xy$, the returned scalar $z$ satisfies $|z-t|\le u|t|$.
              primitive: multiplication
              count: $O(n^3 b^2)$
              unit: flops
              guarantee: In a Newton step on a block of order $m$, the $m$ right-hand sides require at most $m^2(m-1)/2$
                complex product terms in triangular substitution. Each term takes a constant number of real operations.
            - name: Division
              contract:
                if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
                present: For an exact result $t=x/y$ for $y\ne0$, the returned scalar $z$ satisfies $|z-t|\le u|t|$.
              primitive: division
              count: $O(n^2 b^2)$
              unit: flops
              guarantee: A block of order $m$ requires at most $m^2$ complex pivot divisions per Newton step. The sum
                of squared block orders per level is at most $n^2$. Initialization uses a constant number of divisions.
            - name: Negation
              contract:
                if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
                present: Returns the exact negative of the decoded operand.
              primitive: negation
              count: $O(n^2 b^2)$
              guarantee: Forming the adjoint QR basis negates $m^2$ imaginary components per Newton step on a block of
                order $m$. The imaginary-axis shift and level adjoints also use at most quadratic work per block and
                per level, respectively.
            - name: Square root
              contract:
                if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
                present: For an exact result $t=\sqrt x$ for $x\ge0$, the returned scalar $z$ satisfies $|z-t|\le u|t|$.
              primitive: square-root
              count: $O(1)$
              guarantee: For $n>1$, perturbation initialization takes two square roots, one for $\sqrt n$ and one for
                $\sqrt{1/2}$.
        - name: Word operations, draws, queries and control
          contract:
            if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
            present: The real Gaussian and unit-uniform streams are independent. For an ideal draw $z$, the stored sample
              differs from $z$ by at most $u|z|$. The rounding map is measurable. Required dimension literals decode
              exactly and comparisons test the decoded words.
          charge: instructions
          count: $O(n^3 b^2)$
          unit: instructions
          guarantee: Scalar literals and copies, index literals, copies and conversions, tape draws, comparisons, index
            queries and structural instructions each cost one. Their combined count is bounded by the unit-instruction
            bound for the whole program. [Instruction bound](/explore/library/declarations/NLAlib.SpectralSubdivision.schurProgram_instructionCount_le/)
    space:
      peak_memory: $\le36n^2+4n+21+E$ cells
      storage:
      - name: Resident buffers
        count: $6n^2+3$ cells
        details: Matrix input, two scale words, two full factor buffers and one status word.
      - name: Program scratch
        count: $\le30n^2+4n+18$ cells
        details: The maximum number of simultaneously allocated temporary cells.
      - name: Supplied kernel workspace
        count: $\le E$ cells
        details: $E$ bounds the workspace of each call shape supported by the program at these sizes. One kernel workspace
          is live at a time.
    evidence:
      cost_sources:
      - if_declaration: NLAlib.SpectralSubdivision.schurProgram_work_at_dimensions
        present: decl:NLAlib.SpectralSubdivision.schurProgram_work_at_dimensions
      - if_declaration: NLAlib.SpectralSubdivision.schurProgram_kernelCalls_le
        present: decl:NLAlib.SpectralSubdivision.schurProgram_kernelCalls_le
      - if_declaration: NLAlib.SpectralSubdivision.schurProgram_memory
        present: decl:NLAlib.SpectralSubdivision.schurProgram_memory
      - result:spectral-subdivision-cubic-work
      - if_declaration: NLAlib.SpectralSubdivision.schurProgram_work_le_of_schedule
        present: result:spectral-subdivision-scheduled-work
    result:
      assumptions:
        if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
        present: |-
          Let $\mathbf A_0\in\mathbb C^{n\times n}$ have $\|\mathbf A_0\|_2\le1$. Choose rational $0<\delta,p<1/2$. Define $b=\lceil\log_2(64n/(\delta p))\rceil$ and $s=2^b$. Supply $L=204b$, $c=110b$, $\gamma=s^{-4}$, $g=8s^{-102}$ and componentwise rounded entries of $\mathbf A_0$. The ideal tape has independent standard normal and uniform $(0,1]$ draws. Input and sample rounding has relative error at most $u$ and uses a measurable map into a countable set of stored words.
          All real scalar operations satisfy the standard relative-error bounds. The literals $1,1/2$ and the required integer literals through $n$ are exact. Let $\mu(k)$ bound the normwise errors of the three dense kernels at order $k$. Require $u\le s^{-2500}$, $0\le u\mu(k)\le s^{-2500}$ for $k\le n$, and an accuracy range $\Omega\ge s^{360}$.
        absent: For resource bounds take any stored input and any cap values $L,c$. Work and memory include fallback
          runs.
      accuracy:
        if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
        present: |-
          With probability at least $1-p$, the program returns $f=0$, upper triangular $\mathbf T$, and
          $$\|\mathbf A_0-\mathbf Q\mathbf T\mathbf Q^{\mathsf H}\|_2\le\delta,\qquad
          \|\mathbf Q^{\mathsf H}\mathbf Q-\mathbf I\|_2\le\delta.$$
          The residual is measured against the matrix before componentwise input rounding.
        absent: An accepted exact rational output check certifies upper triangularity and the displayed residual and
          orthogonality tolerances for that run.
      finite_execution:
        source: decl:NLAlib.SpectralSubdivision.schurProgram_resources_of_execBounded
        statement: For every returned bounded run, resident payload plus peak scratch fits the byte limit, the log length
          fits the instruction limit, and unit-cost work satisfies the instruction bound in Costs.
      sources:
      - result:spectral-subdivision-checked-output
      - if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_success
        present: decl:NLAlib.SpectralSubdivision.conservativeSchur_success
      - if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_givens_success
        present: decl:NLAlib.SpectralSubdivision.conservativeSchur_givens_success
  scalar-linked:
    contract:
      model_note: Dense matrix operations expand to stored real-word routines. Sampling, index operations and queries
        remain visible to the typed backend.
    procedure:
      input: *id001
      output: *id002
      algorithm: |-
        **Linked operations**

        - **Matrix multiplication** uses `packedMultiply`. For each output entry accumulate the complex row–column products in increasing inner-index order in a fresh matrix, then copy the result to its destination.
        - **Full QR** uses `fullGivensQR`. Copy the input to $\mathbf{F}$ and initialize a square $\mathbf{U}\gets\mathbf{I}$. In each column, eliminate entries below the diagonal from bottom to top. For adjacent entries $a,e$, form the real radius $\rho=\sqrt{|a|^2+|e|^2}$. Use $(u,v)=(1,0)$ if the computed radius is zero and $(u,v)=(\overline{a}/\rho,\overline{e}/\rho)$ otherwise. On each remaining column replace the two entries $(x,y)$ by $(ux+vy,-\overline{v}x+\overline{u}y)$. Write the eliminated entry as zero and multiply the two corresponding columns of $\mathbf{U}$ on the right by the adjoint rotation. Return $(\mathbf{U},\mathbf{F})$.

        - **Checked right triangular solve.** Solve each row in increasing column order, subtracting the previously solved entries times the corresponding column of $\mathbf{F}$ and dividing by the diagonal. A zero pivot sets the failure flag.

        The link table forwards scalar, index and sample instructions to the backend. [Link table](/explore/library/declarations/NLAlib.SpectralSubdivision.scalarTable/) · [Multiplication](/explore/library/declarations/NLAlib.SpectralSubdivision.packedMultiply/) · [Full QR](/explore/library/declarations/NLAlib.SpectralSubdivision.fullGivensQR/)
      algorithm_sources:
      - decl:NLAlib.SpectralSubdivision.scalarSchurProgram
      - decl:NLAlib.SpectralSubdivision.scalarTable
      - decl:NLAlib.SpectralSubdivision.packedMultiply
      - if_declaration: NLAlib.SpectralSubdivision.packedRightSolve
        present: decl:NLAlib.SpectralSubdivision.packedRightSolve
      - decl:NLAlib.SpectralSubdivision.fullGivensQR
    work:
      cost: For any input, $L$ is the level cap and $c$ the Newton cap. For the scheduled breakdown take $b=\lceil\log_2(64n/(\delta
        p))\rceil$, $L=204b$ and $c=110b$, where $0<\delta,p<1/2$ are the requested accuracy and failure bound. The scheduled
        total is $O(n^3 b^2)$ ops.
      operation_measure: work
      operations:
      - name: Total work
        total: true
        count: $O(n^2+n^3L(c+1))$
        unit: ops
        guarantee: |-
          The whole-program Lean bound for a returning execution is
          $$Lc(3100n^3+2000n^2+300n)+L(3820n^3+2059n^2+849n+428)+166n^2+29n+243.$$
          The five groups below price each scalar, index, sampling, query and control instruction at one op. With $t=L(c+1)$ the independent per-instruction inventory gives
          $$W_{\rm scalar}\le 390n^2+2n+46+t(6423n^3+86n^2+95n).$$
        operations:
        - name: Real scalar arithmetic
          charge: instructions
          count: $O(n^3 b^2)$
          unit: scalar operations
          guarantee: Additions, subtractions, products, quotients, negations and square roots on real components.
          operations:
          - name: Addition
            primitive: addition
            count: $O(n^3 b^2)$
            unit: flops
            guarantee: Includes real dot-product accumulation and the componentwise Newton average. See `ScalarOp.add`.
          - name: Subtraction
            primitive: subtraction
            count: $O(n^3 b^2)$
            unit: flops
            guarantee: Includes projector formation and the real trace tests for split ranks. See `ScalarOp.sub`.
          - name: Multiplication
            primitive: multiplication
            count: $O(n^3 b^2)$
            unit: flops
            guarantee: A packed $a\times e$ by $e\times d$ product uses $8aed$ real multiplications. A Givens elimination
              in column $j$ uses four for its coefficients and $16(r-j+m)$ for its two updates, with zero-based $j$.
              See `ScalarOp.mul`.
          - name: Division
            primitive: division
            count: $O(n^2 b^2)$
            unit: flops
            guarantee: Used by triangular substitution, the perturbation scale and Givens normalization. See `ScalarOp.div`.
          - name: Negation
            primitive: negation
            count: $O(n^3 b^2)$
            guarantee: Used for the imaginary-axis cut and complex conjugation. See `ScalarOp.neg`.
          - name: Square root
            primitive: square-root
            count: $O(n^2 b^2)$
            guarantee: A full $m\times r$ QR visits $r(2m-r-1)/2$ Givens pairs, each with one radius. Initialization
              also computes two square roots. See `ScalarOp.sqrt`.
        - name: Word and index operations
          charge: instructions
          count: $O(n^3 b^2)$
          unit: instructions
          guarantee: Literal writes, word copies and conversion from a dimension to a scalar.
          operations:
          - name: Scalar literal
            primitive: scalar-literal
            count: $O(n^3 b^2)$
            guarantee: Includes initialization and clearing entries below completed blocks. See `ScalarOp.lit`.
          - name: Scalar copy
            primitive: scalar-copy
            count: $O(n^3 b^2)$
            guarantee: Copies one real component. See `ScalarOp.copy`.
          - name: Index literal
            primitive: index-literal
            count: $O(n^2 b)$
            guarantee: Stores block sizes, positions and candidate ranks. See `IndexOp.lit`.
          - name: Index copy
            primitive: index-copy
            count: $O(n b)$
            guarantee: The snapshot copies up to $n$ block sizes per level. See `IndexOp.copy`.
          - name: Index to scalar
            primitive: index-to-scalar
            count: $O(n^2 b)$
            guarantee: Converts the order or a candidate rank for numerical operations. See `IndexOp.toScalar`.
        - name: Random draws
          charge: instructions
          count: $O(n^2 b)$
          unit: draws
          guarantee: Counts words consumed on the two named streams.
          operations:
          - name: Gaussian draws
            primitive: gaussian-draws
            count: $O(n^2 b)$
            guarantee: Initialization consumes $2n^2$ words at $n>1$. An interior split adds $2mr$ words at order $m$
              and rank $r$. See `SampleOp.draw`.
          - name: Uniform draws
            primitive: uniform-draws
            count: $O(1)$
            guarantee: Initialization at $n>1$ uses two offsets. See `SampleOp.draw`.
        - name: Queries
          charge: instructions
          count: $O(n^2 b^2)$
          unit: queries
          guarantee: Counts comparisons and queries on stored indices.
          operations:
          - name: Less than
            primitive: less-than
            count: $0$
            guarantee: Unused by this program. See `CmpTst.lt`.
          - name: Less than or equal
            primitive: less-than-or-equal
            count: $O(n^2 b)$
            guarantee: Tests both ends of the rank acceptance interval. See `CmpTst.le`.
          - name: Equality
            primitive: equality
            count: $0$
            guarantee: Unused by this program. See `CmpTst.eq`.
          - name: Zero test
            primitive: zero-test
            count: $O(n^2 b^2)$
            guarantee: Checks pivots, flags and Givens radii. See `CmpTst.isZero`.
          - name: Positive test
            primitive: positive-test
            count: $0$
            guarantee: Unused by this program. See `CmpTst.isPos`.
          - name: Read unsigned index
            primitive: read-unsigned-index
            count: $O(n^2 b)$
            guarantee: Reads stored sizes, offsets and ranks at the declared bounds. See `IdxTst.toNat`.
          - name: Floor scalar to index
            primitive: floor-scalar-to-index
            count: $0$
            guarantee: Unused by this program. See `IdxTst.scalarFloor`.
        - name: Structural instructions
          charge: instructions
          count: $O(n^3 b^2)$
          unit: instructions
          guarantee: Charges for evaluating addresses and indices, executing control flow and managing temporary storage.
          operations:
          - name: Read index variable
            primitive: read-index-variable
            count: $O(n^3 b^2)$
            guarantee: Reads an index from its environment. See `Bookkeeping.indexVar`.
          - name: Read index constant
            primitive: read-index-constant
            count: $O(n^3 b^2)$
            guarantee: Evaluates a literal index. See `Bookkeeping.indexConst`.
          - name: Index addition
            primitive: index-addition
            count: $O(n^3 b^2)$
            guarantee: Computes a sum in an index expression. See `Bookkeeping.indexAdd`.
          - name: Index multiplication
            primitive: index-multiplication
            count: $O(n^3 b^2)$
            guarantee: Computes a product in an index expression. See `Bookkeeping.indexMul`.
          - name: Index subtraction
            primitive: index-subtraction
            count: $O(n^3 b^2)$
            guarantee: Computes a truncated difference. See `Bookkeeping.indexSub`.
          - name: Index division
            primitive: index-division
            count: $O(n b)$
            guarantee: Includes the decreasing rank caps. See `Bookkeeping.indexDiv`.
          - name: Resolve operand address
            primitive: resolve-operand-address
            count: $O(n^3 b^2)$
            guarantee: Resolves a buffer and its word offset. See `Bookkeeping.operand`.
          - name: Skip
            primitive: skip
            count: $O(n^2 b^2)$
            guarantee: Executes an empty statement. See `Bookkeeping.skip`.
          - name: Sequence
            primitive: sequence
            count: $O(n^3 b^2)$
            guarantee: Advances between consecutive statements. See `Bookkeeping.sequence`.
          - name: Choose branch
            primitive: choose-branch
            count: $O(n^2 b^2)$
            guarantee: Dispatches on a conditional. See `Bookkeeping.branch`.
          - name: Loop control
            primitive: loop-control
            count: $O(n^3 b^2)$
            guarantee: Enters or finishes a counted loop. See `Bookkeeping.loop`.
          - name: Loop iteration
            primitive: loop-iteration
            count: $O(n^3 b^2)$
            guarantee: Begins a loop round. See `Bookkeeping.round`.
          - name: Early loop exit
            primitive: early-loop-exit
            count: $0$
            guarantee: Unused by the fixed loop tree. See `Bookkeeping.exit`.
          - name: Bind index
            primitive: bind-index
            count: $O(n^2 b)$
            guarantee: Binds the result of an index query. See `Bookkeeping.bindIdx`.
          - name: Allocate buffer
            primitive: allocate-buffer
            count: $O(n b^2)$
            guarantee: Opens a scoped temporary buffer. See `Bookkeeping.allocate`.
          - name: Release buffer
            primitive: release-buffer
            count: $O(n b^2)$
            guarantee: Closes a scoped temporary buffer. See `Bookkeeping.release`.
          - name: Enter procedure frame
            primitive: enter-procedure-frame
            count: $O(n^3 b^2)$
            guarantee: Enters a subroutine frame. See `Bookkeeping.frame`.
    space:
      peak_memory: $\le52n^2+6n+105$ cells
      storage:
      - name: Resident buffers
        count: $6n^2+3$ cells
        details: Matrix input, two scale words, two factor buffers and status.
      - name: Program scratch
        count: $\le46n^2+6n+102$ cells
        details: Includes the multiplication temporary, Givens QR workspace and triangular-substitution buffers. Each
          stored word uses one abstract cell. Primitive operations and queries require zero extra scratch.
    evidence:
      cost_sources:
      - decl:NLAlib.SpectralSubdivision.scalarSchurProgram
      - if_declaration: NLAlib.SpectralSubdivision.scalarSchurProgram_work_le
        present: decl:NLAlib.SpectralSubdivision.scalarSchurProgram_work_le
      - if_declaration: NLAlib.SpectralSubdivision.scalarSchurProgram_memory
        present: decl:NLAlib.SpectralSubdivision.scalarSchurProgram_memory
    result:
      assumptions:
        if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_scalar_success
        present: |-
          Let $n\ge1$, $\|\mathbf A_0\|_2\le1$, and let the rational accuracy and failure tolerances satisfy $0<\delta,p<1/2$. Define $b=\lceil\log_2(64n/(\delta p))\rceil$, $s=2^b$, $L=204b$, $c=110b$, $\gamma=s^{-4}$ and $g=8s^{-102}$. The stored input and independent Gaussian and uniform tape words use measurable componentwise relative rounding with countable range.
          All scalar operations obey relative error $u$, with exact literals $1,1/2$ and the integers through $n$. The packed product and checked triangular solve must implement their respective word maps and satisfy their normwise error contracts with coefficient $\mu(k)$. Assume $\mu(k)\ge\mu_{\rm qr}(k)$, $0\le u\le s^{-2500}$, $0\le u\mu(k)\le s^{-2500}$ for $k\le n$, and $\Omega\ge s^{360}$.
        absent: The work and memory bounds hold for all cap values and any returned execution. The Givens accuracy bound
          uses adversarial relative arithmetic with $0\le u\le1/100$ and an exact stored one.
      accuracy:
        if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_scalar_success
        present: |-
          With probability at least $1-p$, the scalar program returns zero status, upper triangular $\mathbf T$, and factors satisfying
          $$\|\mathbf A_0-\mathbf Q\mathbf T\mathbf Q^{\mathsf H}\|_2\le\delta,\qquad
          \|\mathbf Q^{\mathsf H}\mathbf Q-\mathbf I\|_2\le\delta.$$
          The product and checked-solve contracts are hypotheses. The scalar Givens QR implementation supplies its execution and error guarantees with $\mu_{\rm qr}(d)=24d^2(1+24u)^{d^2}$ for $d=\max(m,r)$ on an $m\times r$ input. If $24d^2u\le1/2$, then $\mu_{\rm qr}(d)\le48d^2$.
        absent: |-
          For each $m\times r$ QR input $\mathbf B$, the scalar program returns a full $m\times m$ basis $\widehat{\mathbf Q}$ and upper trapezoidal $\widehat{\mathbf R}$. For $d=\max(m,r)$ there is a unitary $\mathbf U$ with $\|\widehat{\mathbf Q}-\mathbf U\|_2\le\mu_{\rm qr}(d)u$ and $\|\mathbf B-\mathbf U\widehat{\mathbf R}\|_2\le\mu_{\rm qr}(d)u\|\mathbf B\|_2$, where $\mu_{\rm qr}(d)=24d^2(1+24u)^{d^2}$. If $24d^2u\le1/2$, then $\mu_{\rm qr}(d)\le48d^2$.
          For the whole scalar program, an accepted exact rational output check certifies both Schur error bounds. The probability theorem with verified Givens QR applies to a dense interpreter with supplied product and checked-solve contracts. End-to-end probabilistic accuracy for the fully linked scalar program remains open.
      finite_execution:
        source: decl:NLAlib.SpectralSubdivision.runScalarTyped_resources
        statement: On every returned scalar-linked run, resident bytes plus actual peak scratch and the instruction log
          fit their launch limits. Each instruction count is bounded by its entry in the linked program’s static count,
          and peak scratch is bounded by its static peak.
      sources:
      - result:spectral-subdivision-checked-output
      - if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_givens_success
        present: decl:NLAlib.SpectralSubdivision.conservativeSchur_givens_success
      - if_declaration: NLAlib.SpectralSubdivision.conservativeSchur_scalar_success
        present: decl:NLAlib.SpectralSubdivision.conservativeSchur_scalar_success
      - if_declaration: NLAlib.SpectralSubdivision.FullQR.linked_isMatrixQR
        present: decl:NLAlib.SpectralSubdivision.FullQR.linked_isMatrixQR
      - if_declaration: NLAlib.SpectralSubdivision.runScalarTyped_sound
        present: decl:NLAlib.SpectralSubdivision.runScalarTyped_sound
::: end-implementation

## @analysis Optional output certificate

The optional exact rational [output check](/explore/library/declarations/NLAlib.SpectralSubdivision.checkOutput/) tests one pair of factors against the original input.

{{ statement:spectral-subdivision-checked-output }}

## @analysis Grid separation and instruction count

{{ statement:spectral-subdivision-grid-separation }}

{{ statement:spectral-subdivision-instruction-count }}

## @background

{{ generated:mathematical-method }}

{{ generated:source-guides }}
