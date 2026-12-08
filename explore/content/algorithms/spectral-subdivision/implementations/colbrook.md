---
uid: cec4f3b4-d43c-40ad-b55e-f9bbaca6b552
kind: implementation
id: colbrook
algorithm: spectral-subdivision
title: Colbrook’s randomized complex Schur solver
summary: Randomized spectral subdivision for the complex Schur form, with a supplied norm bound or automatic Frobenius scaling.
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
  title: Library signature · Dense Ops
- id: scalar-linked
  title: Linked program · scalar arithmetic
  requires_program: NLAlib.SpectralSubdivision.scalarSchurProgram
implementation_declarations:
- NLAlib.SpectralSubdivision.schurProgram
source_guides:
- docs/algorithms/Logarithmic-Precision-Schur.md
search_aliases:
- Colbrook finite precision Schur
- logarithmic precision Schur decomposition
---

::: implementation-theorem
id: checked-subdivision
label: Main theorem
title:
  if_declaration: NLAlib.SpectralSubdivision.schurWithRadius_success
  present: |-
    Complex Schur factorization by spectral subdivision
  absent: |-
    Worst-case work of scheduled dense subdivision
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
    input:
    - name: $\mathbf{A}$
      type: Complex $n\times n$ matrix
      details: Column-major buffer of real and imaginary word pairs.
    - if_declaration: NLAlib.SpectralSubdivision.schurWithRadius_success
      present:
        name: $R$
        type: Positive radius with $\|\mathbf{A}\|_2\le R$
        details: The automatic-scaling variant computes its own radius.
    - name: $\delta,p$
      type: Requested accuracy and failure probability
      details: Positive rational requests below one half. They are arguments to the schedule.
    - name: $\tau$
      type: Tape supplying Gaussian and uniform draws
      details: Each Gaussian real component occupies one word. The grid uses two uniform words. Draws on the two streams are independent and rounded on storage.
    output:
    - name: $\mathbf{Q}$
      type: Complex $n\times n$ basis
    - name: $\mathbf{T}$
      type: Upper triangular complex $n\times n$ factor on success
    - if_declaration: NLAlib.SpectralSubdivision.schurWithRadius_success
      present:
        name: Failure
        type: No factor pair
        details: The driver returns a pair only when the inner program completes with status zero.
      absent:
        name: Status
        type: Zero for completion, one for fallback
        details: Fallback writes the identity basis and a zero factor.
    assumptions:
      if_declaration: NLAlib.SpectralSubdivision.schurWithRadius_success
      present: |-
        Fix $\mathbf{A}\in\mathbb C^{n\times n}$, $n\ge1$, a radius $R\ge\|\mathbf{A}\|_2$ with $R>0$, and rational $0<\delta,p<1/2$. Set $\alpha=2^{\lceil\log_2 R\rceil}$, $\varepsilon=\delta/2$ and $b=\lceil\log_2(64n/(\varepsilon p))\rceil$. Use $L=204b$ alternating cuts and at most $c=110b$ Newton steps per cut. Assume independent rounded draws, relative-error scalar arithmetic, and dense kernels meeting the precision and range bounds below.
      absent: |-
        Fix an order $n\ge1$ and rational $0<\delta,p<1/2$. Use the schedule below with $\alpha=1$ and $b=\log_2(n/(\delta p))$.
    parameter_definitions:
      if_declaration: NLAlib.SpectralSubdivision.schurWithRadius_success
      present: |-
        Set $s=2^b$, the perturbation amplitude $\gamma=s^{-4}$, and the grid spacing $g=8s^{-102}$. Use relative-error scalar arithmetic at unit roundoff $u$, exact required dimension literals, and rounded independent Gaussian and uniform samples. Assume the library accuracy contracts for dense multiplication, full QR and the checked right solve. If $\mu(k)$ is the dimension factor in these error bounds, require $u\le s^{-2500}$, $0\le u\mu(k)\le s^{-2500}$ for $k\le n$, and kernel range $\Omega\ge s^{360}$. The input and output shifts use the unbounded-exponent binary model.

        For automatic scaling, first round the input entries and compute their rounded Frobenius norm $x$. At $x=0$ return $(\mathbf I,\mathbf 0)$. Otherwise take $\alpha=2^{\lfloor\log_2 x\rfloor+2}$ and $\varepsilon=\delta/[64(\lfloor\sqrt n\rfloor+1)]$. Use the same schedule and machine bounds evaluated at this internal tolerance. The norm pass takes at most $120n^2$ instructions. Run the normalized solver on the stored matrix in these units and restore $\mathbf T$ by the same exponent shift.
      absent: |-
        Write $\ell(x)=\max(0,\lceil\log_2 x\rceil)$, $i=\ell(1/\delta)$, $j=\ell(1/p)$ and $b_0=1+\ell(n)+i+j=O(b)$. The level and Newton caps satisfy $L\le1480b_0$ and $c\le3344b_0$. [Cap bounds](/explore/library/declarations/NLAlib.SpectralSubdivision.schedule_caps_le/)

        1. **Perturbation.** Set $\widehat\delta=2^{-i}$, $\beta=2^{-j}/8$ and $v=n\lceil\sqrt{\max\{19,\ell(8n^3/\beta)\}}\rceil$. This gives $\gamma=\widehat\delta\,2^{-\ell(16v)}$.
        2. **Grid.** Set $t=2^{\lceil\ell(9n^3/(\gamma^2\beta))/2\rceil}$ and $\eta=2^{-\lceil\ell(576t^8n^8/(\beta\gamma^8))/6\rceil}$. Then $H=\ell(64/\eta)$ gives $L=2H$ and $g=8\cdot2^{-H}$.
        3. **Newton cap.** Set $k=9nt$, $a=g\beta/(8n)$ and $\sigma=2^{-64}\lceil 2^{64}\sqrt n\rceil$. Take $\mu=\min\{\widehat\delta/12,\eta/(192\sigma t),a/(12t)\}$ and $d=\min\{\mu/L,a/(16nk)\}$. Finally set $s=2^{-\lceil\ell(n^3/\beta)/2\rceil}$ and $z=\min\{1/(16n),sd/(256v)\}$. Take $c=\ell((162/a)\,\ell(8k/z))$. Store $\gamma,g$ in the selected scalar format. [Exact parameter definitions in Lean](/explore/library/declarations/NLAlib.SpectralSubdivision.scheduleOfBits/)
    model_note:
      if_declaration: NLAlib.SpectralSubdivision.schurWithRadius_success
      present: |-
        The supplied-radius driver rounds the entries of $\mathbf A/\alpha$ with $\alpha=2^{\lceil\log_2 R\rceil}$, runs the subdivision below and restores the factor as $\mathbf T=\alpha\mathbf S$. Its dense kernels are multiplication, full QR and a checked right triangular solve.
      absent: The table lists the complex matrix kernels supplied by the dense backend. [Dense signature](/explore/library/declarations/NLAlib.Ops.DenseOp/)
    algorithm:
      if_declaration: NLAlib.Ops.matrixTrsmFn
      present: The checked right triangular solve makes one kernel call with the upper triangular factor and the identity as right-hand sides. It returns the solution and a status word.
      absent: |-
        For each row $i$ of the identity, visit columns $j$ in increasing order. Subtract $\sum_{k<j}x_{ik}r_{kj}$ from the current right-hand side and divide by $r_{jj}$. Report a zero pivot before dividing.
    algorithm_sources:
    - if_declaration: NLAlib.SpectralSubdivision.schurWithRadius_success
      present: decl:NLAlib.SpectralSubdivision.schurWithRadius
      absent: decl:NLAlib.SpectralSubdivision.schedule?
    - decl:NLAlib.SpectralSubdivision.runTyped
    - if_declaration: NLAlib.Ops.matrixTrsmFn
      present: decl:NLAlib.Ops.matrixTrsmFn
    accuracy:
      if_declaration: NLAlib.SpectralSubdivision.schurWithRadius_success
      present: |-
        With probability at least $1-p$, the driver returns a basis $\mathbf Q$ and an upper triangular $\mathbf T$ satisfying
        $$
        \|\mathbf A-\mathbf Q\mathbf T\mathbf Q^{\mathsf H}\|_2\le\delta R,
        \qquad
        \|\mathbf Q^{\mathsf H}\mathbf Q-\mathbf I\|_2\le\delta .
        $$

        **Corollary (automatic scaling).** For any complex input of the same order, the automatic driver attains residual at most $\delta\|\mathbf A\|_2$ and the same Gram bound with probability at least $1-p$. Both bounds include input rounding.
      absent: |-
        Every returned execution, including fallback, uses $O(n^3 b^2)$ work at cubic kernel prices.
    operation_measure: work
    operations:
    - name: Total work
      total: true
      count: $O(n^3 b^2)$
      guarantee: |-
        The table counts the native subdivision, including fallback. Entrywise scaling and output decoding belong to the enclosing driver. At fixed $\delta,p$ the bound is $O(n^3(1+\log n)^2)$.

        For free caps $L,c$, multiply the following bound by the largest of one and the kernel constants below to bound total work.
        $$\begin{aligned}
        &Lc(300n^3+978n^2+117n)\\
        &\quad+L(194n^3+708n^2+612n+230)+166n^2+29n+243.
        \end{aligned}$$
        [Weighted work bound](/explore/library/declarations/NLAlib.SpectralSubdivision.schurProgram_work_le/)
      operations:
      - name: Matrix multiplication
        count: $O(n^3 b^2)$
        guarantee: |-
          One product of $a\times e$ and $e\times d$ matrices costs at most $C_{\rm mul}(1+\max\{a,e,d\}^3)$ work units. A block of order $m$ uses up to $c$ square products during Newton iteration and one $m\times m$ by $m\times r$ product for an interior split. A completed level also uses three $n\times n$ products.

          Put $h=\lfloor n/2\rfloor$ and $k_j=\lfloor n/j\rfloor$. The $j$-th largest nonsingleton has $m\le k_j$, so there are at most $L[h(c+1)+3]$ calls. Since $\sum_{j=1}^{h}k_j^3\le2n^3$, their total work is at most $C_{\rm mul} L[(c+1)(h+2n^3)+3(1+n^3)]$. [Block-size bound](/explore/library/declarations/NLAlib.SpectralSubdivision.le_rankCap/)
      - name: Full QR
        count: $O(n^3 b^2)$
        guarantee: |-
          Full QR factors an $m\times r$ matrix into a square basis of order $m$ and a factor of the input shape. Here $r\le m$, so one factorization costs at most $C_{\rm qr}(1+m^3)$ work units. Each nonsingleton block uses at most $c$ square Newton factorizations and one sketch factorization with $1\le r<m$. At most $L\lfloor n/2\rfloor(c+1)$ calls occur. Summing the cubic rank caps at each level bounds total QR work by $C_{\rm qr} L(c+1)(\lfloor n/2\rfloor+2n^3)$.
      - if_declaration: NLAlib.Ops.matrixTrsmFn
        present:
          name: Right upper triangular solve
          count: $O(n^3 b^2)$
          guarantee: |-
            One call solves $\mathbf{X}\mathbf{F}=\mathbf{B}$ for $r$ right-hand sides of length $m$ at a price of at most $C_{\rm trsm}(1+\max(r,m)^3)$. At block order $m$, each Newton step makes one call with $r=m$. The status word signals success or a rejected solve.

            At most $Lc\lfloor n/2\rfloor$ calls occur. Summing the cubic block-size bounds gives total work at most $C_{\rm trsm}Lc(\lfloor n/2\rfloor+2n^3)$. [Accuracy contract](/explore/library/declarations/NLAlib.IsTrsmErr/)
      - if_declaration: NLAlib.Ops.matrixTrsmFn
        present:
          name: Direct scalar arithmetic
          count: $O(n^2 b^2)$
          guarantee: This row counts real-word arithmetic outside the three dense kernels. Initial perturbation, shifts, averaging and projector formation are charged here.
          operations:
          - name: Addition
            count: $O(n^2 b^2)$
            guarantee: Newton averaging adds the two real components of each entry on each active block.
          - name: Subtraction
            count: $O(n^2 b)$
            guarantee: Shifts and projector formation visit at most quadratically many entries per level. Rank tests also use subtraction.
          - name: Multiplication
            count: $O(n^2 b^2)$
            guarantee: Newton averaging rescales each real component after adding the inverse iterate. Initialization also scales the perturbation and grid.
          - name: Division
            count: $O(1)$
            guarantee: Perturbation initialization computes the scale and the fraction one half. Pivot divisions belong to the triangular solve.
          - name: Negation
            count: $O(n^2 b^2)$
            guarantee: Includes adjoints of the QR bases and the imaginary-axis shifts.
          - name: Square root
            count: $O(1)$
            guarantee: Perturbation initialization takes two square roots when $n>1$.
        absent:
          name: Direct scalar arithmetic
          count: $O(n^3 b^2)$
          guarantee: Each direct add, subtract, multiply, divide, negate or square root costs one. The dense signature supplies multiplication and full QR. The Newton step solves $\mathbf{X}\mathbf{F}=\mathbf{I}$ by checked row substitution. This costs $O(m^3)$ real operations at block order $m$. Arithmetic inside multiplication and QR is charged in the two kernel rows.
          operations:
          - name: Addition
            count: $O(n^3 b^2)$
            guarantee: Each row solve accumulates complex products. Additions also enter the perturbation and Newton averages.
          - name: Subtraction
            count: $O(n^3 b^2)$
            guarantee: The row solves subtract the accumulated inner products. Shifts, projectors and rank tests also use subtraction.
          - name: Multiplication
            count: $O(n^3 b^2)$
            guarantee: In a Newton step on a block of order $m$, the $m$ right-hand sides require at most $m^2(m-1)/2$ complex product terms in triangular substitution. Each term takes a constant number of real operations.
          - name: Division
            count: $O(n^2 b^2)$
            guarantee: A block of order $m$ requires at most $m^2$ complex pivot divisions per Newton step. The sum of squared block orders per level is at most $n^2$. Initialization uses a constant number of divisions.
          - name: Negation
            count: $O(n^2 b^2)$
            guarantee: Forming the adjoint QR basis negates $m^2$ imaginary components per Newton step on a block of order $m$. The imaginary-axis shift and level adjoints also use at most quadratic work per block and per level, respectively.
          - name: Square root
            count: $O(1)$
            guarantee: For $n>1$, perturbation initialization takes two square roots, one for $\sqrt n$ and one for $\sqrt{1/2}$.
      - name: Word operations, draws, queries and control
        count: $O(n^3 b^2)$
        guarantee: |-
          Scalar literals and copies, index literals, copies and conversions, tape draws, comparisons, index queries and structural instructions each cost one. Their combined count is bounded by the unit-instruction bound for the whole program. [Instruction bound](/explore/library/declarations/NLAlib.SpectralSubdivision.schurProgram_instructionCount_le/)
    peak_by_format:
    - name: Scalar words
      holds: Input, scales, factors, status and matrix temporaries
      peak: $6n^2+3$ resident words plus $O(n^2)$ scratch words
    - name: Unsigned index words
      holds: Block sizes, snapshot, offset and rank
      peak: At most $2n+3$ words
    - name: Kernel workspace
      holds: Private scratch for the active dense kernel
      peak: At most $E(n)$ bytes
    memory_notes: With minimally sized buffers, the byte bound is $O(w_s n^2+w_i n+E(n))$, where $w_s,w_i$ are the scalar and index word widths in bytes and $E(n)$ bounds one kernel call at dimensions up to $n$. [Typed memory model](/explore/library/declarations/NLAlib.Ops.DenseInteger.resources/)
    sources:
    - result:spectral-subdivision-instruction-count
    - if_declaration: NLAlib.SpectralSubdivision.schurWithRadius_success
      present: decl:NLAlib.SpectralSubdivision.schurProgram_work_le_of_conservativeSchedule
      absent: result:spectral-subdivision-scheduled-work
    - if_declaration: NLAlib.SpectralSubdivision.schurWithRadius_success
      present: decl:NLAlib.SpectralSubdivision.schurWithRadius_success
    - if_declaration: NLAlib.SpectralSubdivision.relativeSchur_success
      present: decl:NLAlib.SpectralSubdivision.relativeSchur_success
    - if_declaration: NLAlib.SpectralSubdivision.returnsApproxSchur_of_levels
      present: decl:NLAlib.SpectralSubdivision.returnsApproxSchur_of_levels
    - if_declaration: NLAlib.SpectralSubdivision.specNorm_sub_inv_le_of_qr_trsm
      present: decl:NLAlib.SpectralSubdivision.specNorm_sub_inv_le_of_qr_trsm
    - result:spectral-subdivision-cubic-work
    - decl:NLAlib.SpectralSubdivision.initialBytes_problem
    - decl:NLAlib.Ops.staticPeak
    finite_execution:
      source: decl:NLAlib.SpectralSubdivision.schurProgram_resources_of_execBounded
      statement: For every returned bounded run, resident payload plus peak scratch fits the byte limit, the log length fits the instruction limit, and unit-cost work satisfies the instruction bound in Costs.
  scalar-linked:
    input:
    - name: $\mathbf A$
      type: Stored complex square matrix of order $n\ge1$.
    - name: $L,c,\gamma,g$
      type: Level cap, Newton iteration cap, perturbation amplitude and grid spacing.
    - name: $\tau$
      type: Tape of Gaussian and uniform words.
    output:
    - name: $\mathbf Q,\mathbf S$
      type: Complex square factor buffers of order $n$.
    - name: Status
      type: Zero on completion. Fallback writes the identity basis, a zero factor and status one.
    assumptions: |-
      Fix a stored input and a tape. Use level and Newton caps $L,c=O(b)$, where $b=1+\log_2(n/(\varepsilon p))$ for internal accuracy request $\varepsilon$ and failure request $p$. Charge one unit per scalar, index, sampling and control instruction.
    model_note: Dense matrix operations expand to stored real-word routines. Sampling, index operations and queries remain visible to the typed backend.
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
    accuracy: The linked certificate bounds work and storage for every returned execution, including fallback. Transferring the dense probability bound to these scalar routines also requires numerical accuracy contracts for their multiplication, QR and solve implementations.
    operation_measure: work
    operations:
    - name: Total work
      total: true
      count: $O(n^3 b^2)$
      guarantee: |-
        Each scalar, index, draw, query and control instruction has unit weight, including the instructions inside the linked dense routines. At fixed $\delta,p$ the bound is $O(n^3(1+\log n)^2)$. The table covers the linked inner program. For free caps write $t=L(c+1)$. Summing the whole-program instruction budgets derived from the size-ranked block visits gives
        $$W_{\rm scalar}\le 390n^2+2n+46+t(6423n^3+86n^2+95n).$$
        Substitute the displayed caps, both $O(b)$, to obtain the table. The five groups below partition this unit count.
      operations:
      - name: Real arithmetic
        count: $O(n^3 b^2)$
        guarantee: Additions, subtractions, products, quotients, negations and square roots on real components.
        operations:
        - name: Addition
          count: $O(n^3 b^2)$
          guarantee: Includes real dot-product accumulation and the componentwise Newton average. See `ScalarOp.add`.
        - name: Subtraction
          count: $O(n^3 b^2)$
          guarantee: Includes projector formation and the real trace tests for split ranks. See `ScalarOp.sub`.
        - name: Multiplication
          count: $O(n^3 b^2)$
          guarantee: A packed $a\times e$ by $e\times d$ product uses $8aed$ real multiplications. A Givens elimination in column $j$ uses four for its coefficients and $16(r-j+m)$ for its two updates, with zero-based $j$. See `ScalarOp.mul`.
        - name: Division
          count: $O(n^2 b^2)$
          guarantee: Used by triangular substitution, the perturbation scale and Givens normalization. See `ScalarOp.div`.
        - name: Negation
          count: $O(n^3 b^2)$
          guarantee: Used for the imaginary-axis cut and complex conjugation. See `ScalarOp.neg`.
        - name: Square root
          count: $O(n^2 b^2)$
          guarantee: A full $m\times r$ QR visits $r(2m-r-1)/2$ Givens pairs, each with one radius. Initialization also computes two square roots. See `ScalarOp.sqrt`.
      - name: Word and index operations
        count: $O(n^3 b^2)$
        guarantee: Literal writes, word copies and conversion from a dimension to a scalar.
        operations:
        - name: Scalar literal
          count: $O(n^3 b^2)$
          guarantee: Includes initialization and clearing entries below completed blocks. See `ScalarOp.lit`.
        - name: Scalar copy
          count: $O(n^3 b^2)$
          guarantee: Copies one real component. See `ScalarOp.copy`.
        - name: Index literal
          count: $O(n^2 b)$
          guarantee: Stores block sizes, positions and candidate ranks. See `IndexOp.lit`.
        - name: Index copy
          count: $O(n b)$
          guarantee: The snapshot copies up to $n$ block sizes per level. See `IndexOp.copy`.
        - name: Index to scalar
          count: $O(n^2 b)$
          guarantee: Converts the order or a candidate rank for numerical operations. See `IndexOp.toScalar`.
      - name: Random draws
        count: $O(n^2 b)$
        guarantee: Counts words consumed on the two named streams.
        operations:
        - name: Gaussian draws
          count: $O(n^2 b)$
          guarantee: Initialization consumes $2n^2$ words at $n>1$. An interior split adds $2mr$ words at order $m$ and rank $r$. See `SampleOp.draw`.
        - name: Uniform draws
          count: $O(1)$
          guarantee: Initialization at $n>1$ uses two offsets. See `SampleOp.draw`.
      - name: Queries
        count: $O(n^2 b^2)$
        guarantee: Counts comparisons and queries on stored indices.
        operations:
        - name: Less than
          count: $0$
          guarantee: Unused by this program. See `CmpTst.lt`.
        - name: Less than or equal
          count: $O(n^2 b)$
          guarantee: Tests both ends of the rank acceptance interval. See `CmpTst.le`.
        - name: Equality
          count: $0$
          guarantee: Unused by this program. See `CmpTst.eq`.
        - name: Zero test
          count: $O(n^2 b^2)$
          guarantee: Checks pivots, flags and Givens radii. See `CmpTst.isZero`.
        - name: Positive test
          count: $0$
          guarantee: Unused by this program. See `CmpTst.isPos`.
        - name: Read unsigned index
          count: $O(n^2 b)$
          guarantee: Reads stored sizes, offsets and ranks at the declared bounds. See `IdxTst.toNat`.
        - name: Floor scalar to index
          count: $0$
          guarantee: Unused by this program. See `IdxTst.scalarFloor`.
      - name: Structural instructions
        count: $O(n^3 b^2)$
        guarantee: Charges for evaluating addresses and indices, executing control flow and managing temporary storage.
        operations:
        - name: Read index variable
          count: $O(n^3 b^2)$
          guarantee: Reads an index from its environment. See `Bookkeeping.indexVar`.
        - name: Read index constant
          count: $O(n^3 b^2)$
          guarantee: Evaluates a literal index. See `Bookkeeping.indexConst`.
        - name: Index addition
          count: $O(n^3 b^2)$
          guarantee: Computes a sum in an index expression. See `Bookkeeping.indexAdd`.
        - name: Index multiplication
          count: $O(n^3 b^2)$
          guarantee: Computes a product in an index expression. See `Bookkeeping.indexMul`.
        - name: Index subtraction
          count: $O(n^3 b^2)$
          guarantee: Computes a truncated difference. See `Bookkeeping.indexSub`.
        - name: Index division
          count: $O(n b)$
          guarantee: Includes the decreasing rank caps. See `Bookkeeping.indexDiv`.
        - name: Resolve operand address
          count: $O(n^3 b^2)$
          guarantee: Resolves a buffer and its word offset. See `Bookkeeping.operand`.
        - name: Skip
          count: $O(n^2 b^2)$
          guarantee: Executes an empty statement. See `Bookkeeping.skip`.
        - name: Sequence
          count: $O(n^3 b^2)$
          guarantee: Advances between consecutive statements. See `Bookkeeping.sequence`.
        - name: Choose branch
          count: $O(n^2 b^2)$
          guarantee: Dispatches on a conditional. See `Bookkeeping.branch`.
        - name: Loop control
          count: $O(n^3 b^2)$
          guarantee: Enters or finishes a counted loop. See `Bookkeeping.loop`.
        - name: Loop iteration
          count: $O(n^3 b^2)$
          guarantee: Begins a loop round. See `Bookkeeping.round`.
        - name: Early loop exit
          count: $0$
          guarantee: Unused by the fixed loop tree. See `Bookkeeping.exit`.
        - name: Bind index
          count: $O(n^2 b)$
          guarantee: Binds the result of an index query. See `Bookkeeping.bindIdx`.
        - name: Allocate buffer
          count: $O(n b^2)$
          guarantee: Opens a scoped temporary buffer. See `Bookkeeping.allocate`.
        - name: Release buffer
          count: $O(n b^2)$
          guarantee: Closes a scoped temporary buffer. See `Bookkeeping.release`.
        - name: Enter procedure frame
          count: $O(n^3 b^2)$
          guarantee: Enters a subroutine frame. See `Bookkeeping.frame`.
    peak_by_format:
    - name: Scalar words
      holds: Input, scales, factors, status and matrix temporaries (including the linked kernel work arrays)
      peak: $6n^2+3$ resident words plus $O(n^2)$ scratch words
    - name: Unsigned index words
      holds: Block sizes, snapshot, offset and rank
      peak: At most $2n+3$ words
    memory_notes: With minimally sized buffers, the byte bound is $O(w_s n^2+w_i n)$, where $w_s,w_i$ are the scalar and index word widths in bytes.
    sources:
    - decl:NLAlib.Ops.staticPeak
    finite_execution:
      source: decl:NLAlib.SpectralSubdivision.runScalarTyped_resources
      statement: On every returned scalar-linked run, resident bytes plus actual peak scratch and the instruction log fit their launch limits. Each instruction count is bounded by its entry in the linked program’s static count, and peak scratch is bounded by its static peak.
::: end-implementation-theorem

## Optional output certificate

The optional exact rational [output check](/explore/library/declarations/NLAlib.SpectralSubdivision.checkOutput/) tests one pair of factors against the original input.

{{ statement:spectral-subdivision-checked-output }}

## Mathematical method

{{ generated:mathematical-method }}

{{ generated:source-guides }}
