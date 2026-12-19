---
uid: c4c95246-b768-591e-9acc-0d7479c59c31
kind: implementation
id: shah-eigh
algorithm: hermitian-spectral-bisection
title: Shah’s EIGH with a supplied radius
summary: Randomized Hermitian diagonalization by spectral bisection, with a spectral-norm residual and a bound on the loss of orthogonality.
status: ready
sections_collapsed: true
library_algorithm: spectral-bisection
library_results: false
arithmetic_models:
- id: float-machine
  analyses: [hermitian-spectral-bisection/shah-eigh]
  title: Adversarial relative real scalar arithmetic with supplied matrix kernels
  custom_model: true
- id: classical-dense
  analyses: [hermitian-spectral-bisection/shah-eigh]
  title: Standard real scalar arithmetic
  library_model:
    declaration: NLAlib.Ops.StdModel
    program: NLAlib.SpectralBisection.bisectionScalarProgram
    check: NLAlib.SpectralBisection.bisectionScalarProgram_stdCalls
uses:
- matrix-sign-newton-schulz
- deflation
search_aliases:
- Shah’s randomized Hermitian eigensolver
- Randomized, finite precision
- Shah bisection
- Randomized spectral bisection
order: 0
source_guides:
- docs/algorithms/Spectral-Bisection.md
---

At each block, EIGH chooses a random real shift $s$ and applies Newton–Schulz to the scaled, shifted matrix. The exact sign acts as $-1$ on eigenvectors below the shift and $+1$ on those above it. From its computed approximation $\mathbf X$, EIGH forms $(\mathbf I-\mathbf X)/2$ and $(\mathbf I+\mathbf X)/2$ to approximate the projectors onto the two subspaces. [Newton–Schulz iteration for the matrix sign](/explore/algorithms/matrix-sign-newton-schulz/)

The outer bisection then estimates the subspace dimensions from the projector trace. When both sides are occupied, it projects Gaussian samples and uses full QR to extract bases. It compresses the matrix on each side and repeats the split on the smaller blocks. When one side is empty, it recenters the block and continues with a narrower interval. The stored program processes one depth at a time and assembles the saved bases in reverse order. Its theorem bounds the final reconstruction error and the loss of orthogonality together. [Subspace extraction](/explore/algorithms/deflation/) · [Shah, §4, Algorithm 3](https://arxiv.org/html/2408.09880v1#S4)

::: implementation
schema: implementation/v1
id: counted-diagonalization
label: Main theorem
title: Randomized diagonalization of a Hermitian matrix
procedure:
  input:
  - name: $\mathbf{A}$
    type: Stored Hermitian matrix of order $n$.
  - name: $R$
    type: Supplied radius. The accuracy theorem assumes $\|\mathbf{A}\|_2\le R$.
  - name: $\delta$
    type: Stopping tolerance for the bisection.
  - name: $L,c$
    type: Bisection depth cap and maximum number of Newton–Schulz updates per active block.
  - name: $\beta$
    type: Sign convergence threshold.
  - name: $\tau$
    type: Random tape for the uniform shifts and Gaussian sketches.
  output:
  - name: $\mathbf{Q}$
    type: Complex $n\times n$ basis matrix.
  - name: $\mathbf{d}$
    type: Real vector of $n$ eigenvalue estimates, paired with the columns of $\mathbf{Q}$.
  algorithm: |-
    Use zero-based indices and rounded word arithmetic. In Hermitian shifts and divisions, compute the upper triangle, make the diagonal real and fill the lower triangle by conjugation. The two dense kernels are matrix multiplication and full QR.

    1. Place $(\mathbf{A},n)$ in slot $0$ at depth $0$. Set $\rho_0=R$ and $\eta_0=\delta$. For each depth $h=0,\ldots,L$, perform steps 2–6.
    2. Put $\ell=L+h$, $t=\rho_h/2$, $\rho_{h+1}=(1/2+2/\ell)\rho_h$ and $\eta_{h+1}=(1-1/\ell)\eta_h$. Draw $n$ uniform words on $[-1,1]$, followed by $4n^2$ standard Gaussian words. Pair successive Gaussian words as real and imaginary parts of an $n\times 2n$ column-major array $\mathbf{Z}$. Visit occupied slots $a$ in increasing order. Write $\mathbf{B}$ for the matrix in slot $a$ and $k$ for its order.
    3. If $k=1$, record the leaf $(\mathbf{I}_1,[\operatorname{Re} \mathbf{B}_{00}])$. Otherwise, if $\rho_h\le\eta_h R$, record $(\mathbf{I}_k,\mathbf{0})$. In either case continue to the next slot. For every other slot set $s=(\rho_h/\ell)u_a$ using uniform word $u_a$, and set $\mathbf{X}=(\mathbf{B}-s\mathbf{I})/(2\rho_h)$.
    4. Multiply $\mathbf{W}=\mathbf{X}\mathbf{X}$. Test whether every real and imaginary component of the Hermitian shift $\mathbf{W}-\mathbf{I}$ belongs to $[-\beta/(4k),\beta/(4k)]$. On a passing test or after $c$ updates, retain $\mathbf{X}$. Otherwise multiply $\mathbf{V}=\mathbf{X}(3\mathbf{I}-\mathbf{W})$, using a Hermitian shift for the second factor, set $\mathbf{X}=(\mathbf{V}+\mathbf{V}^{\mathsf H})/4$, and repeat this step.
    5. Form $\mathbf{P}_{\pm}=(\mathbf{I}\pm\mathbf{X})/2$. Add $1/2$ to the real trace of $\mathbf P_+$, clamp the result to $[0,k]$, and take its floor as $r$. The positive and negative child sizes are $r$ and $k-r$, with shifts $\sigma_+=t$ and $\sigma_-=-t$. If either size is zero, store $\mathbf{B}-\sigma\mathbf{I}$ in slot $a$ at depth $h+1$, using the shift of the nonempty child. Record that shift and continue.
    6. For each side $b=0,1$ (positive, negative), form the $k\times k$ matrix with entries $\mathbf{G}_{ij}=\mathbf{Z}_{i,2(a+j)+b}\sqrt{1/2}$. Compute $(\mathbf{Q}_b,\mathbf{R}_b)=\operatorname{qr}(\mathbf{P}_b\mathbf{G})$. Take the first $r_b$ columns of the returned basis matrix $\mathbf{Q}_b$ as $\mathbf{V}_b$, where $r_b$ is that child’s size. Multiply $\mathbf{C}=(\mathbf{V}_b^{\mathsf H}\mathbf{B})\mathbf{V}_b$. Store $(\mathbf{C}+\mathbf{C}^{\mathsf H})/2-\sigma_b\mathbf{I}$ as the child matrix, in slot $a$ for the positive side and $a+r$ for the negative side. Save both bases and shifts.
    7. At depth $L+1$ assign $(\mathbf{I}_k,\mathbf{0})$ to each remaining slot. Visit depths $L,\ldots,0$ in reverse. Keep each leaf’s factors. At a one-child node copy its basis and add its signed shift to each child eigenvalue. At a split, multiply each stored $\mathbf{V}_b$ by its child basis, concatenate the resulting columns in positive-then-negative order, and concatenate the two eigenvalue vectors after adding their respective shifts. Return the root factors.
  algorithm_sources:
  - decl:NLAlib.SpectralBisection.bisectionProgram
  - if_declaration: NLAlib.SpectralBisection.bisectionWithRadius
    present: decl:NLAlib.SpectralBisection.bisectionWithRadius
result:
  assumptions: |-
    Let $\mathbf A$ be a stored Hermitian matrix of order $n\ge2$. Suppose $R>0$ bounds $\|\mathbf A\|_2$ and $0<\delta\le2^{-15}$. Fix a failure probability $0<p\le1$ for the following parameter choices.

    **Depth and sign tolerance.** Set the bisection depth cap $L=\lceil\log_2(1/\delta)\rceil+5$, put $m=\min(n,L+1)$ and $g=\sqrt{\ln(96nm/p)}$, and choose a stored sign tolerance $B/2\le\beta\le B$, where
    $$B=\frac{(L-1)^2\delta\sqrt p}{52L^2(2L-1)\sqrt{nm\min(n,\mathrm e)}\,(2\sqrt{2n}+g)}.$$

    **Newton–Schulz cap.** Set $x=p/[12nL(L+1)]$, $y=\beta/(16n)$ and
    $$s=\tfrac52+2\log_2(1/\min(x,1/2))+\log_2\log_2(1/y).$$
    Allow at most $c=\lceil s\rceil$ Newton–Schulz updates per active block. More generally, the theorem allows any $L\ge\lceil\log_2(1/\delta)\rceil+5$, $0<\beta\le B$ and integer $c\ge s$, with $B$ and $s$ evaluated at those choices.

    **Arithmetic and sampling.** Use the per-operation contracts under [Operation contracts](#counted-diagonalization-operation-guarantees). Let $u$ be unit roundoff and $\Omega$ the upper magnitude covered by the error bounds. Use the relative-error case $f=0$ of the library contracts. For an in-range scalar result $t$, a rounded result $\widehat t$ satisfies $|\widehat t-t|\le u|t|$. Integer literals through $\max(n,4)$ are exact. Let $\mu_M(d)$ and $\mu_Q(d)$ be nonnegative, nondecreasing normwise error factors for multiplication and full QR at dimension $d$, and $c_N\ge0$ the Gaussian sampler error factor. The ideal tape has independent uniform draws on $[-1,1]$ and independent standard real Gaussian draws, independent across streams. The rounding maps for both streams are measurable with countable range.

    **Precision and range.** Define $a=4\mu_M(n)+10+10\sqrt n$ and $b=4\mu_Q(n)+4\sqrt n(c_N+1)+2\mu_M(n)+1$. Require
    $$146nL(L+1)au\le p\beta,\qquad 2048(n+s+1)au\le\beta,\qquad 16bu\le\beta,$$
    $$16(2R+n+2L+2\sqrt{2n}+g)\le\Omega.$$
  accuracy: |-
    With probability at least $1-p$, the returned basis $\mathbf Q$ and eigenvalue estimates $\mathbf d$ satisfy
    $$\|\mathbf A-\mathbf Q\operatorname{diag}(\mathbf d)\mathbf Q^{\mathsf H}\|_2\le2\delta R,\qquad 1-\delta/3\le\sigma_i(\mathbf Q)\le1+\delta/3\quad(1\le i\le n).$$
models:
  float-machine:
    contract:
      model_note: Each scalar, sampling, query or control instruction costs one op. Supplied kernels are charged at their
        call dimensions.
    work:
      cost: &id001
        if_declaration: NLAlib.SpectralBisection.partitionedBisectionAlgorithm
        present: $T(k)$ is a monotone, superadditive bound on the price of one supplied multiplication or QR call whose
          dimensions are at most $k$.
        absent: $T_{\rm MM}(k)$ and $T_{\rm QR}(k)$ bound the price of one multiplication or QR call at dimensions up
          to $k$. Both bounds are monotone and superadditive.
      operation_measure: work
      operations:
      - name: Total work
        total: true
        count:
          if_declaration: NLAlib.SpectralBisection.partitionedBisectionAlgorithm
          present: $O((L+1)(c+1)[n^2+T(n)])$
          absent: $O((L+1)[(c+1)(n^3+T_{\rm MM}(n))+T_{\rm QR}(n)])$
        unit: ops
        guarantee:
          if_declaration: NLAlib.SpectralBisection.partitionedBisectionAlgorithm
          present: |-
            At each depth the occupied block orders $j_i$ satisfy $\sum_i j_i\le n$, hence $\sum_i j_i^2\le n^2$. Counting the executed loops, including sampling and reverse assembly, gives at most $10^6(L+1)(c+1)(n+1)^2$ ops outside the matrix kernels.

            Each node uses at most $2c+9$ products and two full QR calls. Summing each kernel price over the actual block orders gives the displayed bound. With one common monotone, superadditive price $T(j)$ covering either kernel at dimension $j$, the Lean certificate bounds work and sequential span by
            $$10^6(L+1)(c+1)(n+1)^2+(L+1)(2c+11)T(n).$$
          absent: |-
            An order-$j$ node uses at most $2c+9$ products and two full QR factorizations. At a given depth the occupied block orders sum to at most $n$. Superadditivity therefore bounds kernel work over all levels by $(L+1)[(2c+9)T_{\rm MM}(n)+2T_{\rm QR}(n)]$ ops.

            The certified scalar and control bound charges up to $n$ block slots at each depth as if each had order $n$. Charging a quadratic pass to every slot gives $n\cdot n^2=n^3$. A pass that visits only the entries of the actual blocks of orders $k_i$ touches at most $\sum_i k_i^2\le n^2$ entries. Proving this sharper bound for the full program requires accounting for the loops over slots, sampling, and reconstruction as well. [Library cost analysis](/explore/library/guides/spectral-bisection/)
        operations:
        - name: Matrix multiplication
          contract: For decoded inputs $\mathbf{A},\mathbf{B}$, put $t=\|\mathbf{A}\|_2\|\mathbf{B}\|_2$ and let $d$
            be their largest dimension. If $t\le\Omega$, the returned product $\mathbf{C}$ satisfies $\|\mathbf{A}\mathbf{B}-\mathbf{C}\|_2\le\mu_M(d)u\max(t,f)$.
          primitive: matrix-multiply
          charge: kernel
          calls:
            shape: $i\times r$ by $r\times s$, with $\max(i,r,s)\le j$ in an order-$j$ node
            multiplicity: $\le (2c+9)n(L+1)$
            price:
              if_declaration: NLAlib.SpectralBisection.partitionedBisectionAlgorithm
              present: $T(j)$ ops for a complex product with largest dimension $j$.
              absent: $T_{\rm MM}(j)$ ops for a complex product with largest dimension $j$.
          count: $\le (L+1)(2c+9)T_{\rm MM}(n)$
          unit: ops
          guarantee: An order-$j$ block uses at most $2c+1$ sign products, two projector products, four compression products
            and two reconstruction products, with all dimensions at most $j$.
        - name: Full QR
          contract: For an $m\times r$ input, let $\mathbf{A}$ denote the decoded input matrix and $(\mathbf{Q},\mathbf{R})$
            the decoded outputs of full QR. The computed basis $\mathbf{Q}$ is $m\times m$ and the factor $\mathbf{R}$
            is $m\times r$. Set $d=\max(m,r)$. If $\|\mathbf{A}\|_2\le\Omega$, then $\mathbf{R}$ is upper trapezoidal
            and there is a unitary matrix $\mathbf{U}$ such that $\|\mathbf{U}-\mathbf{Q}\|_2\le\mu_Q(d)u$ and $\|\mathbf{A}-\mathbf{U}\mathbf{R}\|_2\le\mu_Q(d)u\max(\|\mathbf{A}\|_2,f)$.
          primitive: full-qr
          charge: kernel
          calls:
            shape: $j\times j$, full basis and factor
            multiplicity: $\le 2n(L+1)$
            price:
              if_declaration: NLAlib.SpectralBisection.partitionedBisectionAlgorithm
              present: $T(j)$ ops for full QR of a complex square matrix of order $j$.
              absent: $T_{\rm QR}(j)$ ops for full QR of a complex square matrix of order $j$.
          count: $\le 2(L+1)T_{\rm QR}(n)$
          unit: ops
          guarantee: Each two-child split of order $j$ factors two projected matrices. With $b_{h,j}$ such splits at
            depth $h$, the QR contribution is at most $2\sum_{h=0}^{L}\sum_j b_{h,j}T_{\rm QR}(j)$ ops. [Level bound](/explore/library/declarations/NLAlib.SpectralBisection.sum_slotWork_le/)
        - name: Right upper triangular solve
          primitive: right-upper-triangular-solve
          contract: Solve $\mathbf X\mathbf R=\mathbf B$ for upper triangular $\mathbf R$ and return the status word.
            A zero pivot signals failure.
          count: $0$
          unit: ops
          charge: kernel
          unused: true
          guarantee: The program makes no triangular solves.
          calls:
            shape: Right solve with a triangular coefficient matrix.
            multiplicity: $0$
            price: The model’s supplied price at the dimensions of this call.
        - name: Scalar arithmetic and words
          count: $O((L+1)(c+1)n^3)$
          unit: ops
          charge: instructions
          guarantee: Each instruction costs one op.
          operations:
          - name: Addition
            primitive: addition
            contract: For decoded operands $x,y$, let $t=x+y$. If $|t|\le\Omega$, the decoded result $z$ satisfies $|z-t|\le
              u\max(|t|,f)$.
            guarantee: For $t=x+y$, $|\widehat t-t|\le u|t|$.
            count: $\le (2c+6)(L+1)n^3+1$
          - name: Subtraction
            primitive: subtraction
            contract: For decoded operands $x,y$, let $t=x-y$. If $|t|\le\Omega$, the decoded result $z$ satisfies $|z-t|\le
              u\max(|t|,f)$.
            guarantee: For $t=x-y$, $|\widehat t-t|\le u|t|$.
            count: $\le (2c+7)(L+1)n^3+1$
          - name: Multiplication
            primitive: multiplication
            contract: For decoded operands $x,y$, let $t=xy$. If $|t|\le\Omega$, the decoded result $z$ satisfies $|z-t|\le
              u\max(|t|,f)$.
            guarantee: For $t=xy$, $|\widehat t-t|\le u|t|$.
            count: $\le 5(L+1)n^3+2$
          - name: Division
            primitive: division
            contract: For decoded operands $x,y$ with $y\ne0$, let $t=x/y$. If $|t|\le\Omega$, the decoded result $z$
              satisfies $|z-t|\le u\max(|t|,f)$.
            guarantee: For $t=x/y$ with $y\ne0$, $|\widehat t-t|\le u|t|$.
            count: $\le (3c+14)(L+1)n^3+4$
          - name: Negation
            primitive: negation
            contract: The decoded result is exactly $-x$.
            guarantee: The decoded result is exactly $-x$.
            count: $\le (5c+18)(L+1)n^3+2$
          - name: Square root
            primitive: square-root
            count: $1$
            contract: The Gaussian sampler uses the stored value obtained by square-rooting the machine quotient of one
              by two. The contract controls the resulting normalized complex sample through $c_N$ (see Gaussian draws).
              It does not require a separate rounding theorem for arbitrary square roots.
            guarantee: The scalar machine computes the rounded square root of a nonnegative stored real word.
          - name: Scalar literal
            primitive: scalar-literal
            contract: true
            guarantee: A rational literal $q$ satisfies $|\widehat q-q|\le u|q|$. Natural literals through $\max(n,4)$
              decode exactly.
            count: $\le (7c+20)(L+1)n^3+1$
          - name: Scalar copy
            primitive: scalar-copy
            contract: true
            guarantee: Copies the stored word exactly.
            count: $\le (7c+43)(L+1)n^3+2$
        - &id002
          name: Sampling
          count: $O((L+1)(c+1)n^3)$
          unit: ops
          charge: instructions
          guarantee: Each instruction costs one op.
          operations:
          - name: Uniform draw
            primitive: uniform-draws
            contract: true
            guarantee: The ideal uniform word is independent and uniform on $[-1,1]$. A shift at scale $t\ge0$ has magnitude
              at most $t$ and error at most $u\max(t,f)$.
            count: $n(L+1)$
          - name: Gaussian draw
            primitive: gaussian-draws
            contract: true
            guarantee: Independent standard normal words form complex samples $z=(a+ib)/\sqrt2$. In range the stored
              sample error is at most $c_Nu\max(|z|,f)$.
            count: $4n^2(L+1)$
          - name: Draw from any other stream
            primitive: tape-draw
            count: $0$
            contract: true
            guarantee: Reads one stored word from the named tape stream and advances its position.
            unused: true
        - &id003
          name: Indices
          count: $O((L+1)(c+1)n^3)$
          unit: ops
          charge: instructions
          guarantee: Each instruction costs one op.
          operations:
          - name: Index literal
            primitive: index-literal
            contract: true
            guarantee: Stores the machine literal for the supplied dimension, exact through the admitted literal bound.
            count: $\le 11n(L+1)+n+2$
          - name: Index copy
            primitive: index-copy
            count: $0$
            contract: true
            guarantee: Copies the index word exactly.
            unused: true
          - name: Index to scalar
            primitive: index-to-scalar
            contract: true
            guarantee: Converts a natural dimension using the scalar literal rule.
            count: $\le 4n(L+1)+L+2$
          - name: Read unsigned index
            primitive: read-unsigned-index
            contract: true
            guarantee: Decodes the stored natural value into the bounded index register.
            count: $\le 4n(L+1)+n$
          - name: Floor scalar to index
            primitive: floor-scalar-to-index
            contract: true
            guarantee: Returns the natural floor of the decoded scalar, clipped below at zero.
            count: $\le n(L+1)$
        - name: Comparisons
          count: $O((L+1)(c+1)n^3)$
          unit: ops
          charge: instructions
          guarantee: Each instruction costs one op.
          operations:
          - &id004
            name: Less than
            primitive: less-than
            count: $0$
            contract: true
            guarantee: Tests the strict order of the decoded operands.
            unused: true
          - &id005
            name: Less than or equal
            primitive: less-than-or-equal
            contract: true
            guarantee: Tests the non-strict order of the decoded operands.
            count: $\le (4c+5)(L+1)n^3$
          - &id006
            name: Equality
            primitive: equality
            contract: true
            guarantee: Tests equality of the decoded operands.
            count: $\le cn(L+1)$
          - name: Zero test
            primitive: zero-test
            count: $0$
            contract: true
            unused: true
            guarantee: Tests whether the decoded scalar equals zero.
          - &id007
            name: Positive test
            primitive: positive-test
            count: $0$
            contract: true
            guarantee: Tests whether the decoded scalar is positive.
            unused: true
        - name: Bookkeeping
          count: $O((L+1)(c+1)n^3)$
          unit: ops
          charge: instructions
          guarantee: Each instruction costs one op.
          operations:
          - name: Read index variable
            primitive: read-index-variable
            contract: true
            guarantee: Read the current value of a bound index.
            count: $\le (171c+964)(L+1)n^3+253$
          - name: Read index constant
            primitive: read-index-constant
            contract: true
            guarantee: Evaluate a constant index.
            count: $\le (39c+239)(L+1)n^3+71$
          - name: Index addition
            primitive: index-addition
            contract: true
            guarantee: Add two indices.
            count: $\le (63c+348)(L+1)n^3+44$
          - name: Index subtraction
            primitive: index-subtraction
            contract: true
            guarantee: Subtract two indices in index arithmetic.
            count: $\le 34n(L+1)+3n+L+1$
          - name: Index multiplication
            primitive: index-multiplication
            contract: true
            guarantee: Multiply two indices.
            count: $\le (37c+243)(L+1)n^3+28$
          - &id008
            name: Index division
            primitive: index-division
            count: $0$
            contract: true
            guarantee: Compute the integer quotient of two indices.
            unused: true
          - name: Resolve operand address
            primitive: resolve-operand-address
            contract: true
            guarantee: Resolve an operand reference to its storage location.
            count: $\le (98c+494)(L+1)n^3+176$
          - &id009
            name: Skip
            primitive: skip
            contract: true
            guarantee: Execute an empty instruction.
            count: $\le (2c+3)(L+1)n^3$
          - name: Sequence
            primitive: sequence
            contract: true
            guarantee: Sequence two program statements.
            count: $\le (14c+70)(L+1)n^3+25$
          - name: Choose branch
            primitive: choose-branch
            contract: true
            guarantee: Select a branch using the computed condition.
            count: $\le (4c+5)(L+1)n^3$
          - name: Loop control
            primitive: loop-control
            contract: true
            guarantee: Execute the control instruction for a loop.
            count: $\le (15c+84)(L+1)n^2+11$
          - name: Loop iteration
            primitive: loop-iteration
            contract: true
            guarantee: Begin a loop iteration.
            count: $\le (17c+91)(L+1)n^3+3$
          - &id010
            name: Early loop exit
            primitive: early-loop-exit
            contract: true
            guarantee: Exit the current loop early.
            count: $\le n(L+1)$
          - &id011
            name: Bind index
            primitive: bind-index
            contract: true
            guarantee: Bind the result of an index query.
            count: $\le 5n(L+1)+n$
          - name: Allocate buffer
            primitive: allocate-buffer
            contract: true
            guarantee: Open a scoped temporary buffer.
            count: $\le 26n(L+1)+2L+13$
          - name: Release buffer
            primitive: release-buffer
            contract: true
            guarantee: Release a scoped temporary buffer.
            count: $\le 26n(L+1)+2L+13$
          - name: Enter procedure frame
            primitive: enter-procedure-frame
            contract: true
            guarantee: Enter a subroutine frame.
            count: $\le (13c+72)(L+1)n^3+24$
      work_breakdown_note:
        if_declaration: NLAlib.SpectralBisection.partitionedBisectionAlgorithm
        present: |-
          $L$ and $c$ are supplied caps. The active block orders at each depth sum to at most $n$.
          The kernel charge is at most $(L+1)(2c+11)T(n)$ ops. The other executed instructions
          cost at most $10^6(L+1)(c+1)(n+1)^2$ ops.
    space:
      peak_memory: $\le 6n^2L+36n^2+4nL$ $+8n+2L+27+E(n)$ machine-word cells
      storage:
      - &id012
        name: Input and output buffers
        count: $4n^2+n+3$ cells
        details: The input matrix and output basis each occupy $2n^2$ real words. The eigenvalue output occupies $n$
          words and the parameter buffer holds three.
      - name: Peak scratch
        count: $\le 6n^2L+32n^2+4nL+7n+2L+24+E(n)$ cells
        details: Counts simultaneously live program temporaries and the workspace of the active kernel.
        parts:
        - &id013
          name: Program temporaries
          count: $\le 6n^2L+32n^2+4nL+7n+2L+24$ cells
          details: The fixed program reserves space for block data, saved bases, samples, and bookkeeping through depth
            $L$.
        - name: Kernel workspace
          count: $\le E(n)$ cells
          details: $E(n)$ is the largest workspace declared for one multiplication or full QR with operand dimensions
            at most $n$.
    evidence:
      cost_sources:
      - decl:NLAlib.SpectralBisection.countedBisectionAlgorithm
      - decl:NLAlib.Ops.stmtWeightedCost_le_countPoly
      - if_declaration: NLAlib.SpectralBisection.partitionedBisectionAlgorithm
        present: decl:NLAlib.SpectralBisection.partitionedBisectionAlgorithm
    result:
      finite_execution: &id014
        source: decl:NLAlib.Ops.RandomizedClaim.holds_finite
        statement: Fix the input and backend before sampling. If its indices and stored words are admitted, its capacities
          cover the certified resident storage and instruction budget, and its interpretation, arithmetic and finite
          primitives satisfy the claim on the prescribed tapes, the bounded run returns factors satisfying the supplied-radius
          guarantee with probability at least $1-p$.
      sources:
      - result:spectral-bisection-operation-count-accuracy
      - if_declaration: NLAlib.SpectralBisection.partitionedBisectionClaim
        present: decl:NLAlib.SpectralBisection.partitionedBisectionClaim
      - if_declaration: NLAlib.SpectralBisection.bisectionWithRadius_success
        present: decl:NLAlib.SpectralBisection.bisectionWithRadius_success
      - decl:NLAlib.SpectralBisection.bisectionRoutine_meets
      - decl:NLAlib.SpectralBisection.initialBytes_add_staticPeak_workspaceEnvelope_le
  classical-dense:
    contract:
      model_note: The library’s standard scalar arithmetic is used with explicit stored-index operations and draws from
        the supplied tape. Each scalar, sampling, query, or control instruction costs one op. The scalar result follows
        from the supplied-radius theorem when the linked multiplication, QR and sampling operations satisfy its local
        contracts. The linking identity preserves the returned factors on each tape.
    procedure:
      algorithm: Packed classical multiplication implements matrix products. Full Givens QR implements the square QR
        calls.
      algorithm_sources:
      - if_declaration: NLAlib.SpectralBisection.scalarWithRadius
        present: decl:NLAlib.SpectralBisection.scalarWithRadius
      - if_declaration: NLAlib.SpectralBisection.scalarWithRadius_eq
        present: decl:NLAlib.SpectralBisection.scalarWithRadius_eq
      - if_declaration: NLAlib.SpectralBisection.bisectionScalarProgram
        present: decl:NLAlib.SpectralBisection.bisectionScalarProgram
      - decl:NLAlib.SpectralBisection.bisectionProgram
    work:
      cost: *id001
      operation_measure: work
      operations:
      - name: Total work
        total: true
        count: $O((L+1)(c+1)n^3)$
        unit: ops
        guarantee: For $n\ge2$, at each depth the active block orders sum to at most $n$, so their cubes sum to at most
          $n^3$. Each order-$j$ split uses two square QR calls. Across a depth these calls perform at most $n(n-1)$ rotations.
          Each rotation takes one square root. Initialization uses one more. Random draws come from the outer program.
        operations:
        - name: Scalar arithmetic and words
          count: $O((L+1)(c+1)n^3)$
          unit: ops
          charge: instructions
          guarantee: Each instruction costs one op.
          operations:
          - name: Addition
            primitive: addition
            contract: For decoded operands $x,y$, let $t=x+y$. If $|t|\le\Omega$, the decoded result $z$ satisfies $|z-t|\le
              u\max(|t|,f)$.
            guarantee: For $t=x+y$, $|\widehat t-t|\le u|t|$.
            count: $\le (10c+77)(L+1)n^3+1$
          - name: Subtraction
            primitive: subtraction
            contract: For decoded operands $x,y$, let $t=x-y$. If $|t|\le\Omega$, the decoded result $z$ satisfies $|z-t|\le
              u\max(|t|,f)$.
            guarantee: For $t=x-y$, $|\widehat t-t|\le u|t|$.
            count: $\le (6c+41)(L+1)n^3+1$
          - name: Multiplication
            primitive: multiplication
            contract: For decoded operands $x,y$, let $t=xy$. If $|t|\le\Omega$, the decoded result $z$ satisfies $|z-t|\le
              u\max(|t|,f)$.
            guarantee: For $t=xy$, $|\widehat t-t|\le u|t|$.
            count: $\le (16c+145)(L+1)n^3+2$
          - name: Division
            primitive: division
            contract: For decoded operands $x,y$ with $y\ne0$, let $t=x/y$. If $|t|\le\Omega$, the decoded result $z$
              satisfies $|z-t|\le u\max(|t|,f)$.
            guarantee: For $t=x/y$ with $y\ne0$, $|\widehat t-t|\le u|t|$.
            count: $\le (3c+18)(L+1)n^3+4$
          - name: Negation
            primitive: negation
            contract: The decoded result is exactly $-x$.
            guarantee: The decoded result is exactly $-x$.
            count: $\le (7c+41)(L+1)n^3+2$
          - name: Square root
            primitive: square-root
            count: $\le 2(L+1)n^2+1$
            contract: The Gaussian sampler uses the stored value obtained by square-rooting the machine quotient of one
              by two. The contract controls the resulting normalized complex sample through $c_N$ (see Gaussian draws).
              It does not require a separate rounding theorem for arbitrary square roots.
            guarantee: The scalar machine computes the rounded square root of a nonnegative stored real word.
          - name: Scalar literal
            primitive: scalar-literal
            contract: true
            guarantee: A rational literal $q$ satisfies $|\widehat q-q|\le u|q|$. Natural literals through $\max(n,4)$
              decode exactly.
            count: $\le (10c+42)(L+1)n^3+1$
          - name: Scalar copy
            primitive: scalar-copy
            contract: true
            guarantee: Copies the stored word exactly.
            count: $\le (21c+138)(L+1)n^3+2$
        - *id002
        - *id003
        - name: Comparisons
          count: $O((L+1)(c+1)n^3)$
          unit: ops
          charge: instructions
          guarantee: Each instruction costs one op.
          operations:
          - *id004
          - *id005
          - *id006
          - name: Zero test
            primitive: zero-test
            contract: true
            guarantee: Tests whether the decoded scalar equals zero.
            count: $\le 2(L+1)n^2$
          - *id007
        - name: Bookkeeping
          count: $O((L+1)(c+1)n^3)$
          unit: ops
          charge: instructions
          guarantee: Each instruction costs one op.
          operations:
          - name: Read index variable
            primitive: read-index-variable
            contract: true
            guarantee: Read the current value of a bound index.
            count: $\le (326c+2294)(L+1)n^3+253$
          - name: Read index constant
            primitive: read-index-constant
            contract: true
            guarantee: Evaluate a constant index.
            count: $\le (140c+1233)(L+1)n^3+71$
          - name: Index addition
            primitive: index-addition
            contract: true
            guarantee: Add two indices.
            count: $\le (134c+1244)(L+1)n^3+44$
          - name: Index subtraction
            primitive: index-subtraction
            contract: true
            guarantee: Subtract two indices in index arithmetic.
            count: $\le (10c+57)(L+1)n^3+1$
          - name: Index multiplication
            primitive: index-multiplication
            contract: true
            guarantee: Multiply two indices.
            count: $\le (63c+405)(L+1)n^3+28$
          - *id008
          - name: Resolve operand address
            primitive: resolve-operand-address
            contract: true
            guarantee: Resolve an operand reference to its storage location.
            count: $\le (232c+1625)(L+1)n^3+176$
          - *id009
          - name: Sequence
            primitive: sequence
            contract: true
            guarantee: Sequence two program statements.
            count: $\le (58c+436)(L+1)n^3+25$
          - name: Choose branch
            primitive: choose-branch
            contract: true
            guarantee: Select a branch using the computed condition.
            count: $\le (4c+6)(L+1)n^3$
          - name: Loop control
            primitive: loop-control
            contract: true
            guarantee: Execute the control instruction for a loop.
            count: $\le (14c+76)(L+1)n^3+11$
          - name: Loop iteration
            primitive: loop-iteration
            contract: true
            guarantee: Begin a loop iteration.
            count: $\le (26c+146)(L+1)n^3+3$
          - *id010
          - *id011
          - name: Allocate buffer
            primitive: allocate-buffer
            contract: true
            guarantee: Open a scoped temporary buffer.
            count: $\le (12c+95)n(L+1)+13$
          - name: Release buffer
            primitive: release-buffer
            contract: true
            guarantee: Release a scoped temporary buffer.
            count: $\le (12c+95)n(L+1)+13$
          - name: Enter procedure frame
            primitive: enter-procedure-frame
            contract: true
            guarantee: Enter a subroutine frame.
            count: $\le (17c+101)(L+1)n^3+24$
      flop_bound: $\le (34c+280)(L+1)n^3+8$ flops (real additions, subtractions, multiplications and divisions)
      work_breakdown_note: |-
        $L$ and $c$ are supplied caps. At each depth the cubes of the active block orders sum to at most $n^3$.
        The linked matrix routines are charged in the scalar and control counts below.
    space:
      peak_memory: $\le 6n^2L+38n^2+4nL$ $+8n+2L+41$ machine-word cells
      storage:
      - *id012
      - name: Peak scratch
        count: $\le 6n^2L+34n^2+4nL+7n+2L+38$ cells
        details: Simultaneously live program and kernel temporaries.
        parts:
        - *id013
        - name: Kernel workspace
          count: $\le 2n^2+14$ cells
          details: Packed multiplication reserves $2is$ real words for its result and ten scratch words. Square QR reserves
            $2j^2$ words for the working factor, four for the rotation coefficients and ten for scratch. Only one kernel
            is active at a time.
    evidence:
      cost_sources:
      - if_declaration: NLAlib.SpectralBisection.bisectionScalarProgram_stdCalls
        present: decl:NLAlib.SpectralBisection.bisectionScalarProgram_stdCalls
      - if_declaration: NLAlib.SpectralBisection.partitionedBisectionAlgorithm
        present: decl:NLAlib.SpectralBisection.partitionedBisectionAlgorithm
      - decl:NLAlib.SpectralBisection.bisectionProgram
      - if_declaration: NLAlib.SpectralSubdivision.packedMultiply
        present: decl:NLAlib.SpectralSubdivision.packedMultiply
      - if_declaration: NLAlib.SpectralSubdivision.fullGivensQR
        present: decl:NLAlib.SpectralSubdivision.fullGivensQR
    result:
      finite_execution: *id014
      sources:
      - if_declaration: NLAlib.SpectralBisection.bisectionWithRadius_success
        present: decl:NLAlib.SpectralBisection.bisectionWithRadius_success
        absent: result:spectral-bisection-operation-count-accuracy
      - if_declaration: NLAlib.SpectralBisection.scalarWithRadius_eq
        present: decl:NLAlib.SpectralBisection.scalarWithRadius_eq
::: end-implementation

## @precision

{{ statement:nlalib-floatmachine-isaccurate-measurereal-not-isapproxdiagonalization-eigh-bisectiondepth-le-of-logb-le-of-haslaw-eighsamplelaw }}

## @guide

{{ generated:source-guides }}
