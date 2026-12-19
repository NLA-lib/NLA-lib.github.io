---
kind: implementation
id: capped
algorithm: matrix-sign-newton-schulz
title: Capped Hermitian Newton–Schulz iteration
summary: A stored scalar program with a matrix multiplication primitive, explicit stopping tests, and a conditional spectral-norm accuracy theorem.
status: ready
sections_collapsed: true
implementation_declarations:
- NLAlib.Sign.signRoutine
- NLAlib.Sign.program
- NLAlib.Sign.initialized
- NLAlib.Sign.loop
- NLAlib.Sign.round
- NLAlib.Sign.step
- NLAlib.Sign.test
arithmetic_models:
- id: word
  analyses: [matrix-sign-newton-schulz/bounds]
  custom_model: true
  guarantees: >-
    Scalar operations and matrix multiplication return their supplied word functions. Comparisons order decoded values, index literals designate their indices, and the decoded zero and one are distinct.
  title: Functional scalar operations and matrix multiplication
- id: guarded
  analyses: [matrix-sign-newton-schulz/bounds]
  custom_model: true
  guarantees: >-
    Within the admitted range, scalar operations and the matrix product meet the finite-range error laws of `FloatMachine.IsArithAccurate`. The model specifies unit roundoff $u$, floor, upper range $\Omega$ and product error factor $\mu(n)$. [Arithmetic assumptions](#section-model-of-arithmetic)
  title: Finite range arithmetic and matrix product error
search_aliases: [SIGN, capped matrix sign, Newton–Schulz sign]
---

::: implementation
schema: implementation/v1
id: stored-sign
label: Main theorem
title: Capped Newton–Schulz matrix sign
procedure:
  input:
  - name: $\mathbf{A}$
    type: Stored complex $n\times n$ matrix
  - name: $\varepsilon,b$
    type: Tolerance and scale, stored in that order
  - name: Iteration cap
    type: Nonnegative integer
  - name: Output block
    type: Separate writable $n\times n$ complex buffer
  output:
  - name: $\widehat{\mathbf{X}}$
    type: Stored $n\times n$ capped sign iterate
  algorithm: |-
    ```text
    allocate t[5], W[2*n*n], V[2*n*n]
    den = rounded_index_literal(4*n)
    eta = epsilon / den; lo = -eta; one = literal(1)
    X = HermitianScale(A, b)
    W = matmul(X, X)
    V = HermitianShift(W, one)
    failed = any real or imaginary word of V lies outside [lo, eta]
    repeat at most cap times while failed:
        V = -HermitianShift(W, literal(3))
        W = matmul(X, V)
        X = HermitianAverage(W, literal(4))
        W = matmul(X, X)
        V = HermitianShift(W, one)
        failed = any word of V lies outside [lo, eta]
    release scratch; return X
    ```
  algorithm_sources:
  - decl:NLAlib.Sign.signRoutine
  - decl:NLAlib.Sign.round
  - decl:NLAlib.Sign.test
work:
  cost: The certificate charges the complete static instruction manifest at the supplied operation weights. For $t$ executed
    updates the listing invokes $2t+1$ matrix multiplications.
  operations:
  - name: Matrix multiplications
    primitive: matrix-multiply
    count: $2t+1$
    guarantee: One initial multiplication and two per executed update. The realized update count $t$ is at most the supplied
      cap.
space:
  storage:
  - name: Stored words
    count: $4n^2+2$ supplied
    details: Two $n\times n$ complex temporaries and five scalars occupy $4n^2+5$ scoped words. Certified peak includes
      primitive workspace.
evidence:
  cost_sources:
  - decl:NLAlib.Sign.initialBytes_problem
result:
  sources:
  - decl:NLAlib.Sign.signRoutine_meets
  - decl:NLAlib.Sign.certifies_signProgram
models:
  word:
    contract:
      model_note: The theorem takes functional scalar and matrix-product contracts on stored words. The caller supplies
        the multiplication; the catalog real product assumes a specific real identity.
    result:
      assumptions: Functional scalar, comparison and multiplication contracts and the live input/output capacities. The
        output is disjoint from both inputs.
      accuracy: For every cap the program stores the exact word result of the capped recurrence, releases scratch, and
        preserves the tape position.
  guarded:
    contract:
      model_note: The Hermitian iteration requires a range guard and a normwise error law for the supplied matrix product.
        These are additional assumptions beyond real scalar arithmetic.
    result:
      assumptions: For Hermitian $\mathbf{A}$ with spectral gap $a>0$, $\|\mathbf{A}\|_2\le b$ and $0<\varepsilon\le1/2$,
        require the [guarded accuracy hypotheses](#section-accuracy) on precision, range, floor and the cap at least
        $N(a/(2b),\varepsilon/(16n))$.
      accuracy: The same counted output obeys $\|\widehat{\mathbf{X}}-\operatorname{sign}(\mathbf{A})\|_2\le\varepsilon$.
      finite_execution:
        source: decl:NLAlib.Sign.signProgram_of_isArithAccurate
        statement: For the bounded execution, require the finite primitive contracts, a successful index and word admission
          check, and limits covering the certified resident payload and unit instruction count. Under those launch conditions
          the bounded program returns a matrix with the same spectral-norm guarantee. Its weighted work and its supplied
          storage plus peak scratch satisfy the displayed bounds on that run.
      sources:
      - decl:NLAlib.Sign.accepts_signProgram_of_isArithAccurate
::: end-implementation

## @background

{{ generated:mathematical-method }}

## @procedure

The routine reads a complex $n\times n$ matrix $\mathbf{A}$ and two scalar words, tolerance $\varepsilon$ followed by scale $b$, and writes an $n\times n$ matrix $\mathbf{X}$. Complex entries use interleaved real and imaginary words in column-major order; entry $(i,j)$ begins at offset $2(jn+i)$. The output block is disjoint from both inputs; the input views may overlap each other. The cap is a natural size argument, fixed independently of the stored values.

Every displayed scalar arithmetic operation is evaluated by the machine. `HermitianShift` subtracts its scalar from diagonal real parts, writes the literal-zero word to diagonal imaginary parts, and completes the lower triangle from the upper. `HermitianScale` divides the upper triangle by its scalar and completes it. `HermitianAverage(Y,d)` forms the upper triangle of $(\mathbf{Y}+\mathbf{Y}^{\mathsf{H}})/d$ and completes it. These transformations expand into scalar instructions; **matrix multiplication remains a supplied primitive**.

The test scans every real and imaginary word, rather than computing a spectral norm. The square computed by a test is cached for the next step. The program performs the initial test even at cap zero, and refreshes the test after each executed step. Exhausting the cap returns the current iterate, whether or not it passed.

{{ generated:implementation-source }}

## @contract

{{ generated:arithmetic-model-selector }}

::: model word
The functional execution model fixes scalar word operations, decoded comparisons, index literals and a matrix multiplication map. The routine judgment assumes `IsScalar`, `IsCmp`, `IsMatrixMul` and `IsIndexLit`, and distinct decoded literal zero and one. It has no convergence, nonzero-divisor or precision premise. Total word operations define an output even for arbitrary parameter words; that fact supplies no numerical accuracy for those inputs.
::: end-model

::: model guarded
The numerical theorem additionally assumes the induced `FloatMachine.IsArithAccurate dec u floor Omega mu` laws: scalar and matrix operations meet the stated finite range and error contracts. Here $u$ is the scalar error parameter, $\mathrm{floor}$ the format floor, $\Omega$ its upper range parameter and $\mu(n)$ the matrix-product error coefficient. The theorem retains the input, range, scale, spectral-gap, error and cap restrictions stated below; it is not an unconditional hardware guarantee.
::: end-model

## @resources

::: definition decl:NLAlib.Sign.wordSpecification name="Resource specification for the fixed program"
The complete instrumented tree determines `staticBudget`: primitive calls, comparisons and structural instructions are counted. Work and span weight this manifest by the supplied dense resource profile; matrix multiplication work and workspace remain parameters. Scratch is `staticPeak` of this same tree, including primitive workspace and any query reservation. Total memory is $4n^2+2$ supplied words plus that scratch bound.
:::

::: theorem decl:NLAlib.Sign.initialBytes_problem name="Supplied storage"
The canonical problem supplies two $2n^2$-word matrix blocks, one input and one uninitialized output, and two parameter words: $4n^2+2$ words in total.
:::

The listing's scoped allocations contain $4n^2+5$ words: two interleaved square work matrices and five scalar cells. This payload is separate from the multiplication primitive's workspace. With $t\le\mathrm{cap}$ executed updates, inspection of the listing gives $2t+1$ matrix multiplications and $O((t+1)n^2)$ scalar arithmetic and comparison work, apart from constant-size initialization. This is a description of the listing, not a closed replacement for the certified instruction manifest. No scalar lowering or bit-operation bound for multiplication is claimed.

## @results

::: theorem decl:NLAlib.Sign.signRoutine_meets name="Total stored result at every cap"
Under the functional primitive contracts, the routine terminates at every matrix order and cap, writes the packed capped `newtonSchulzSign` result and releases scoped workspace. Only the output matrix changes. Successful stopping and numerical convergence are not premises.
:::

::: theorem decl:NLAlib.Sign.certifies_signProgram name="Counted execution of that same result"
The fixed canonical program satisfies its word-result specification with the declared budget, work, span, scratch and total memory. Its tape position is unchanged and its three supplied buffers remain after scoped storage is released.
:::

::: model word
The certificate identifies the machine evaluation exactly. It does not imply that the returned matrix approximates a sign function, or that a passing entrywise test is numerically trustworthy without error and input hypotheses.
::: end-model

::: model guarded
::: definition decl:NLAlib.newtonSchulzSteps name="Required iteration bound"
Write $N(s,e)=\mathsf{newtonSchulzSteps}(s,e)$ for the source's explicit real-valued iteration bound.
:::

::: theorem decl:NLAlib.Sign.accepts_signProgram_of_isArithAccurate name="Accuracy of the actual counted output"
Let all numerical quantities denote decoded values. Suppose $\mathbf{A}$ is Hermitian, every eigenvalue satisfies $|\lambda|\ge a>0$, $\|\mathbf{A}\|_2\le b$, and $0<\varepsilon\le1/2$. Put
$$N_0=N\left(\frac{a}{2b},\frac{\varepsilon}{16n}\right).$$
In addition to the functional execution contracts and accurate-arithmetic laws, assume
$$u\ge0,\quad \mu(n)\ge0,\quad \mathrm{floor}\ge0,\quad
2n\,\mathrm{floor}\le1,\quad 9(n+1)\le\Omega,$$
$$640n\sqrt n\,(8+\mu(n))(N_0+1)u\le \frac{a}{b}\varepsilon,
\qquad N_0\le\mathrm{cap}.$$
Then the actual stored output $\widehat{\mathbf{X}}$ satisfies
$$\|\operatorname{sign}(\mathbf{A})-\widehat{\mathbf{X}}\|_2\le\varepsilon.$$
The same accepted execution carries the resource guarantees of `wordSpecification`; this is a theorem about the program's stored output, rather than only an abstract iterate. The source formula and total arithmetic conventions also cover zero dimension.
:::
::: end-model

## @coverage

This page does not claim an uncapped termination theorem for arbitrary input words, convergence from arbitrary scales, a scalar implementation of matrix multiplication, or a closed numerical instruction count replacing the syntactic manifest. A cap exit alone is not a success certificate. The inverse-based Newton sign iteration and polar iterations have different programs and analyses.
