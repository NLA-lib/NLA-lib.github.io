---
kind: implementation
id: stored-rounded-zero-start
algorithm: preconditioned-conjugate-gradient
title: Stored scalar PCG from zero
summary: Capped rounded PCG on two stored dense matrices, with a physical run-prefix certificate and an explicit instruction bound.
status: ready
order: 2
implementation_declarations:
- NLAlib.Krylov.CG.HSPCG.Rounded.Stored.Certification.program
- NLAlib.Krylov.CG.HSPCG.Rounded.Stored.zeroStartRoutine
- NLAlib.Krylov.CG.HSPCG.Rounded.Stored.scalarBody
- NLAlib.Krylov.CG.HSPCG.StoredContext.table
- NLAlib.Ops.ContextDense.impl
- NLAlib.Ops.StoredDense.row
- NLAlib.Ops.RoundedScalarBlas.table
- NLAlib.Krylov.CG.HSPCG.Rounded.zeroStart
- NLAlib.Krylov.CG.HSPCG.Rounded.solve
- NLAlib.Krylov.CG.HSPCG.Rounded.initializeState
- NLAlib.Krylov.CG.HSPCG.Rounded.rounds
- NLAlib.Krylov.CG.HSPCG.Rounded.guardedStep
- NLAlib.Krylov.CG.HSPCG.step
arithmetic_models:
- id: standard
  guarantees: >-
    Scalar results satisfy $|\widehat t-t|\le u|t|$ with unit roundoff $u$. Comparisons agree with decoded values. The matrix actions and vector operations execute the stored scalar loops with their sequential reduction rules.
  arithmetic: standard
  program: stored-scalar
search_aliases:
- rounded PCG
- zero-start preconditioned conjugate gradient
- dense scalar PCG
---

This program reads a real symmetric positive-definite system matrix $\mathbf{A}$, a
real symmetric positive-definite **inverse** preconditioner $\mathbf{C}$, and a right-hand
side $\mathbf{b}$. Both matrix actions read the supplied dense matrix words through scalar
row loops. The preconditioner is supplied, rather than constructed by the solver.
The endpoint is a certified prefix of a rounded PCG run; reaching the iteration
cap does not assert convergence.

::: implementation
schema: implementation/v1
id: stored-pcg-prefix
label: Main theorem
title: Stored scalar PCG prefix
contract:
  certified_model:
    profile: rounded-real
    algorithm: NLAlib.Krylov.CG.HSPCG.Rounded.Stored.Certification.algorithm
procedure:
  input:
  - name: $\mathbf A,\mathbf C$
    type: Two stored real symmetric positive-definite $n\times n$ matrices
  - name: $\mathbf b$
    type: Right-hand side in $\mathbb R^n$
  - name: $k$
    type: Nonnegative cap
  output:
  - name: $\widehat{\mathbf x}$
    type: Stored iterate of length $n$
  - name: $\widehat{\mathbf r}$
    type: Stored recurrence residual of length $n$
  - name: $\widehat{\mathbf z}$
    type: Stored preconditioned residual of length $n$
  - name: $\widehat{\mathbf p}$
    type: Stored search direction of length $n$
  algorithm: |-
    ```text
    x = literal_zero_vector(n)
    r = copy(b)
    z = dense_scalar_matvec(C, r)
    p = copy(z)
    allocate pairing_cache
    pairing_cache = sequential_dot(r, z)
    for at most cap rounds, while pairing_cache > 0:
        allocate q[n], v[n], t[4]
        rho = sequential_dot(r, z)
        q = dense_scalar_matvec(A, p)
        curvature = sequential_dot(p, q)
        alpha = rho / curvature
        x = axpy(alpha, p, x)
        neg_alpha = -alpha
        r = axpy(neg_alpha, q, r)
        z = dense_scalar_matvec(C, r)
        beta = sequential_dot(r, z) / rho
        v = copy(z)
        v = axpy(beta, p, v)
        p = copy(v)
        release q, v, t
        pairing_cache = sequential_dot(r, z)
    release pairing_cache
    return x, r, z, p
    ```

    All vector operations, both dense products and dot reductions are expanded into scalar loops. The program writes the zero iterate itself.
  algorithm_sources:
  - decl:NLAlib.Krylov.CG.HSPCG.Rounded.Stored.Certification.program
  - decl:NLAlib.Krylov.CG.HSPCG.Rounded.Stored.zeroStartRoutine
work:
  cost: The unit-instruction bound applies to both work and sequential span.
  operations:
  - name: Total unit-cost instructions
    count: $O(n^2k+n^2+nk+k+n+1)$
    unit: instructions
    guarantee: At most $66n^2k+33n^2+228nk+390k+73n+181$ instructions, including scalar operations, comparisons, indexing,
      addressing, loops and allocation.
space:
  storage:
  - name: Abstract cell
    count: $2n^2+5n+S$
    details: Supplied storage includes the two dense matrices, right-hand side and all four output capacities. Scratch
      includes the stopping cache, step buffers and workspace of the actual lowered scalar program. These are abstract
      cells, not native bytes.
    parts:
    - name: Supplied storage
      count: $2n^2+5n$
    - name: Scratch
      count: $S=\operatorname{staticPeak}(R,P_{\mathrm{scalar}})$
evidence:
  cost_sources:
  - decl:NLAlib.Krylov.CG.HSPCG.Rounded.Stored.Certification.eval_countPoly_program
  - decl:NLAlib.Krylov.CG.HSPCG.Rounded.Stored.Certification.countedSpecification
  - decl:NLAlib.Krylov.CG.HSPCG.Rounded.Stored.Certification.initialBytes_problem
result:
  assumptions: |-
    Scalar arithmetic satisfies the standard relative-error model with $u\ge0$, and decoded comparisons are exact. Supply live separated operands with the declared capacities. Let

    $$\sigma(\mathbf A)\subseteq[a_0,a_1],\quad\sigma(\mathbf C)\subseteq[c_0,c_1],\quad a_0,c_0>0.$$

    Choose $0\le E\le1/100$ satisfying `Standard.Accuracy` for both stored dense actions and sequential vector loops (in particular $16u\le E$), and require

    $$6Ea_1\le a_0,\qquad6Ec_1\le c_0,\qquad E\left(1024\frac{a_1}{a_0}\frac{c_1}{c_0}\right)^{k+1}\le\frac12.$$
  accuracy: The run succeeds, releases its scoped scratch and stores the terminal state of a rounded zero-start PCG prefix
    of length $m\le k$ for these same stored matrices and right-hand side. If $m<k$, the stored recurrence residual is
    zero. Zero-length prefixes and a zero right-hand side are included. This residual need not equal $\mathbf b-\mathbf
    A\widehat{\mathbf x}$ after rounding; no solution-error convergence rate is claimed for this endpoint.
  finite_execution:
    source: decl:NLAlib.Krylov.CG.HSPCG.Rounded.Stored.Certification.algorithm_checked
    statement: When the finite backend admits the input sizes and initial words, meets the primitive contracts, and supplies
      the certified payload and instruction budgets, the bounded execution returns the same kind of rounded prefix within
      those limits.
  sources:
  - decl:NLAlib.Krylov.CG.HSPCG.Rounded.Stored.Certification.algorithm_checked
::: end-implementation

## @procedure

The seven caller buffers contain $\mathbf{A}$, $\mathbf{C}$, $\mathbf{b}$, and four length-$n$ output
capacities $x,r,z,p$. Matrix storage is column-major, with entry $(i,j)$ at
offset $jn+i$. The routine isolates the two read-only matrix operands and
requires the buffer separation and capacities expressed by its interface.

```text
x = literal_zero_vector(n)
r = copy(b)
z = dense_scalar_matvec(C, r)
p = copy(z)
allocate pairing_cache
pairing_cache = sequential_dot(r, z)
for at most cap rounds, while pairing_cache > 0:
    allocate q[n], v[n], t[4]
    rho = sequential_dot(r, z)
    q = dense_scalar_matvec(A, p)
    curvature = sequential_dot(p, q)
    alpha = rho / curvature
    x = axpy(alpha, p, x)
    neg_alpha = -alpha
    r = axpy(neg_alpha, q, r)
    z = dense_scalar_matvec(C, r)
    beta = sequential_dot(r, z) / rho
    v = copy(z)
    v = axpy(beta, p, v)
    p = copy(v)
    release q, v, t
    pairing_cache = sequential_dot(r, z)
release pairing_cache
return x, r, z, p
```

The displayed vector operations describe the source recurrence. The actual
certified tree expands every vector operation, both dense products, and all
sequential reductions into scalar instructions. The refreshed pairing is a
stored word used by the next stopping test. The supplied output capacities
need no initialized iterate: the program writes $x=0$ itself.

{{ generated:implementation-source }}

## @contract

{{ generated:arithmetic-model-selector }}

The model uses real words, a scalar machine satisfying `StdModel u id M` with
$u\ge0$, and exact comparisons. No BLAS or operator correctness callback is
assumed at the scalar endpoint. Scalar linking derives those local contracts
from the actual loops. The relative allowance for either dense matrix action
is `StoredContext.relativeError u n`, equal to
`ScalarProducts.roundoff u n` times $\sqrt n$.

::: definition decl:NLAlib.Ops.Standard.Accuracy name="Local accuracy envelope"
For the common allowance $E$, require $0\le E\le1/100$, dense-product error at
most $E$, scalar unit roundoff and sequential dot and vector-division error at
most $E/16$, and vector-update error at most $E$.
:::

The input spectral windows must satisfy
$\sigma(\mathbf{A})\subseteq[a_0,a_1]$ and $\sigma(\mathbf{C})\subseteq[c_0,c_1]$, with
$a_0,c_0>0$. In addition to the local accuracy envelope, require
$$
6Ea_1\le a_0,\qquad 6Ec_1\le c_0,\qquad
E\left(1024\frac{a_1}{a_0}\frac{c_1}{c_0}\right)^{\mathrm{cap}+1}\le\frac12.
$$
These are sufficient hypotheses for this particular rounded prefix theorem.
They are not an unconditional precision recommendation for all PCG runs.
The relative-error model does not supply finite-range or underflow guarantees.

## @resources

::: theorem decl:NLAlib.Krylov.CG.HSPCG.Rounded.Stored.Certification.eval_countPoly_program name="Explicit scalar instruction bound"
For order $n$ and cap $k$, the fixed scalar program has the upper bound
$$66n^2k+33n^2+228nk+390k+73n+181.$$
This counts scalar operations, comparisons and structural instructions,
including index arithmetic, addressing, loops and allocation. The model gives
each instruction unit weight, so the same expression bounds work and span.
It is an upper bound rather than a count of the rounds actually taken.
:::

::: theorem decl:NLAlib.Krylov.CG.HSPCG.Rounded.Stored.Certification.initialBytes_problem name="Caller payload"
The two stored matrices, right-hand side and four state capacities occupy
$2n^2+5n$ abstract scalar cells. This includes all seven supplied buffers.
:::

::: definition decl:NLAlib.Krylov.CG.HSPCG.Rounded.Stored.Certification.countedSpecification name="Complete stored resources"
The packaged specification uses the instruction polynomial for work and span,
the actual scalar tree's `staticCost` instruction manifest, and
`staticPeak RoundedScalarBlas.resources program` for scratch. Total resident
memory is $2n^2+5n$ plus that scratch expression. Scratch includes the stopping
cache, the scoped step buffers and the workspace of the expanded scalar loops.
No native byte or bit-operation estimate is asserted.
:::

## @results

::: theorem decl:NLAlib.Krylov.CG.HSPCG.Rounded.Stored.zeroStartRoutine_meets name="Stored scalar routine judgment"
Under the standard scalar model, exact comparisons, the stated spectral and
precision assumptions, and admitted live operands, the fixed program terminates
and writes four blocks satisfying the rounded zero-start prefix specification.
Both matrix actions come from the supplied stored words.
:::

::: theorem decl:NLAlib.Krylov.CG.HSPCG.Rounded.Stored.Certification.algorithm_checked name="Physical output and resource certificate"
For every admitted input and interpretation of this scalar model, the run
succeeds within the certified budget, work, span, scratch and resident memory.
The four output vectors are the physical endpoint of a rounded PCG prefix of
length $m\le\mathrm{cap}$ for the supplied matrices and right-hand side, with
allowance $E$. The tape position is unchanged. If $m<\mathrm{cap}$, the
stored recurrence residual is zero. Prefix length zero and a zero right-hand
side are included.
:::

::: definition decl:NLAlib.Krylov.CG.HSPCG.Rounded.Stored.Certification.countedAlgorithm name="Certificate with the explicit instruction polynomial"
The counted algorithm keeps the same program, input and accuracy hypotheses,
and physical prefix output, while supplying the displayed polynomial as work
and span.
:::

::: definition decl:NLAlib.Krylov.CG.HSPCG.Rounded.RunPrefix name="Rounded prefix meaning"
A zero-length prefix records the actual initialized state and pairing bound.
A positive-length prefix identifies an existing `PCGRun` with the same matrix,
stored preconditioner action, right-hand side, allowance and terminal state.
The residual here is the recurrence residual; it need not equal $\mathbf{b}-\mathbf{A}\mathbf{x}$ exactly
after rounded updates.
:::

## @coverage

This endpoint does not certify a general starting guess, build an incomplete
factorization preconditioner, or turn the cap into a requested solution-error
tolerance. The exact mathematical PCG convergence results require their own
transfer to a rounded run; they are not asserted as a convergence rate for
this stored scalar endpoint. The matrix-free standard recurrence is a
[different implementation](/explore/algorithms/preconditioned-conjugate-gradient/implementations/standard/).

## @background

{{ generated:mathematical-method }}
