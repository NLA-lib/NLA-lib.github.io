---
kind: implementation
id: standard
algorithm: ldl
title: Scalar LU followed by diagonal extraction
summary: Compute canonical Gaussian factors and copy the upper diagonal into the LDL pivot vector.
status: ready
sections_collapsed: true
arithmetic_models:
- id: exact
  guarantees: >-
    Scalar arithmetic is exact after decoding, and comparisons agree with the decoded ordering.
  arithmetic: exact
  program: stored-scalar
implementation_declarations:
- NLAlib.LDL.factor
- NLAlib.LU.factor
- NLAlib.LU.step
- NLAlib.Ops.copyDiagonal
---

Compute canonical Gaussian factors and copy the upper diagonal into the LDL pivot vector.

::: implementation
schema: implementation/v1
id: ldl-standard-factorization
label: Main theorem
title: Scalar LU followed by diagonal extraction guarantee
procedure:
  input:
  - name: $\mathbf A$
    type: Stored $N\times N$ real matrix
    details: 'Column-major, one numerical word per entry: offset $jN+i$. The source is retained by the declared separated
      interface.'
  - name: $N$
    type: Nonnegative matrix order
  output:
  - name: $\mathbf L$
    type: Stored $N\times N$ lower factor
  - name: $\mathbf d$
    type: Length-$N$ scalar diagonal vector; diagonal blocks are $1\times1$
  algorithm: |-
    `NLAlib.LDL.factor` reads a real symmetric $N\times N$ matrix $\mathbf A$ and writes a square unit lower factor $\mathbf L$ and an $N$-word diagonal vector $\mathbf d$. Matrix buffers use column-major indexing, with $(i,j)$ at $jN+i$.

    ```text
    if N > 0:
        allocate U[N*N]
        run the scalar LU factor routine:
            allocate R[N*N]; copy A to R
            fill both L and U with literal zeros
            for k = 0,...,N-1:
                write literal 1 to L[k,k]
                if R[k,k] == 0: fill L[k+1:N,k] with literal zeros
                else: copy R[k+1:N,k] to L[k+1:N,k] and divide by R[k,k]
                materialize U[k,k:N] from the residual pivot row
                if R[k,k] != 0:
                    save c = R[:,k] and r = R[k,:]
                    a = literal(-1) / R[k,k]
                    for j = 0,...,N-1:
                        s = a * r[j]
                        for i = 0,...,N-1:
                            v = s * c[i]
                            R[i,j] = R[i,j] + v
            release R and saved-operand scratch
        for i = 0,...,N-1: copy U[i,i] to d[i]
        release U
    ```

    The real scalar tree uses guarded normalization and Schur steps; the admitted input makes every pivot nonzero. LDL is obtained from the actual Gaussian factor outputs and a diagonal-copy loop. At $N=0$ the raw body reads no operands, allocates nothing and leaves all memory unchanged.
  algorithm_sources:
  - decl:NLAlib.LDL.factor
  - decl:NLAlib.LU.factor
  - decl:NLAlib.LU.step
  - decl:NLAlib.Ops.copyDiagonal
work:
  cost: |-
    The evaluated instruction polynomial is
    $$W(N)=22N^3+141N^2+255N+93.$$
    It bounds abstract work and sequential span, including diagonal extraction, addressing, comparisons and structural instructions.

    The polynomial bounds full unit-cost instructions and sequential span, including comparisons, addressing, calls, loop control and allocation. It is not a floating-point operation count, parallel span theorem or native elapsed-time estimate.
  operations:
  - name: All charged instructions
    count: $\leq W(N)$
    unit: instructions
    guarantee: The source-tree polynomial above bounds the complete instruction budget, not just the arithmetic calls.
    operations:
    - name: Scalar arithmetic and copies
      guarantee: The displayed loops use separate arithmetic calls and saved operands, in their actual order. Correctness
        and range conditions are those of the selected model.
    - name: Comparisons and stored-index queries
      guarantee: Required branch tests use the declared decoded comparison contracts and are included in the full budget.
    - name: Structure and addressing
      guarantee: Frames, loop control, calls, indexing, address formation and scoped allocations are charged by the instruction
        model.
space:
  storage:
  - name: Abstract unit-width cell
    count: $\leq 4N^2+3N+3$ cells
    details: This is the format used by the existing real-word certificate. The count includes blank output capacity
      and is not a claim that an arbitrary real occupies one native byte.
    parts:
    - name: Supplied source and output capacities
      count: $2N^2+N$ cells
    - name: Additional scoped scratch
      count: $\leq 2N^2+2N+3$ cells
  memory_notes: The source, buffer extents and tape position are preserved by the declared output frame; scoped scratch
    is released. A concrete scalar byte width has not been chosen for this abstract certificate. Numerical word formats
    and finite launch admission are separate from this abstract cell bound.
result:
  assumptions: Supply the original input, admissible dimensions, live buffers, blank output capacities and the separation
    required by the declared routine interface. The selected arithmetic model supplies the additional hypotheses below.
  sources:
  - decl:NLAlib.LDL.Certification.eval_countPoly_program
  - decl:NLAlib.LDL.Certification.staticPeak_program_le
models:
  exact:
    contract:
      certified_model:
        profile: scalar-index-exact
        algorithm: NLAlib.LDL.Certification.algorithm
    result:
      assumptions: |-
        The interpreter satisfies exact scalar and comparison contracts (`IsScalar`, `IsCmp`); its machine satisfies `ExactModel`. The source must be symmetric and all **original canonical Gaussian pivots** must be nonzero:
        $$\mathbf{G}_0=\mathbf A,\qquad \mathbf{G}_{k+1}=\mathsf{eliminationStep}(\mathbf{G}_k,k),\qquad (\mathbf{G}_k)_{kk}\ne0\quad(0\le k<N).$$
        This is an input-only mathematical condition, not a premise about a computed execution. Indefinite matrices satisfying it are included. For $N=0$ the pivot condition is vacuous. A nonempty zero matrix is outside this program's certified domain.

        For the finite-execution part of the boxed certificate, also require successful `Inputs.checkSize` admission, legal initial words, the backend's `FinitePrimitives` contracts, and payload/instruction caps covering the published specification. These are admission and primitive hypotheses; a successful run is a conclusion.
      accuracy: |-
        Every admitted real symmetric input is factored successfully. The actual lower output is canonical `luLower`, and $d_i=(\mathbf{G}_i)_{ii}$ is the original Gaussian pivot. The decoded outputs satisfy
        $$\mathbf A=\mathbf L\operatorname{diag}(\mathbf d)\mathbf L^{\mathsf T},$$
        with $\mathbf L$ unit lower triangular and every $d_i\ne0$. Only the two declared outputs change. The source and all extents are preserved, scoped scratch is released and the tape position is restored. The certificate assumes neither an execution trace nor computed-factor correctness.

        At those admitted finite sizes, `algorithm_checked` also supplies an actual successful bounded execution. Its output obeys the same numerical specification, all reached index/address accesses are safe, and its observed memory and instruction log obey both the specification and the selected machine caps.
      sources:
      - decl:NLAlib.LDL.Certification.algorithm_checked
      - decl:NLAlib.Ops.Algorithm.finiteOutcome
      - decl:NLAlib.Ops.Specification.FiniteOutcome.machineBounds
::: end-implementation

## Lean implementation

{{ generated:implementation-source }}

## Operations and Storage

::: theorem decl:NLAlib.LDL.Certification.eval_countPoly_program name="Scalar LDL instruction work"
The evaluated instruction polynomial is
$$W(N)=22N^3+141N^2+255N+93.$$
It bounds abstract work and sequential span, including diagonal extraction, addressing, comparisons and structural instructions.
:::

::: theorem decl:NLAlib.LDL.Certification.staticPeak_program_le name="Additional scoped storage"
Scratch is bounded by $2N^2+2N+3$ scalar cells: the temporary upper factor, residual, two saved vectors and scalar temporaries. Caller source, blank lower factor and blank diagonal vector add $2N^2+N$, for total resident allowance $4N^2+3N+3$. These conservative bounds include order zero and describe the sequential scalar/index model.
:::

## Accuracy

::: theorem decl:NLAlib.LDL.Certification.algorithm_checked name="Exact Hermitian LDL certificate"
Every admitted real symmetric input is factored successfully. The actual lower output is canonical `luLower`, and $d_i=(G_i)_{ii}$ is the original Gaussian pivot. The decoded outputs satisfy
$$\mathbf A=\mathbf L\operatorname{diag}(\mathbf d)\mathbf L^{\mathsf T},$$
with $\mathbf L$ unit lower triangular and every $d_i\ne0$. Only the two declared outputs change. The source and all extents are preserved, scoped scratch is released and the tape position is restored. The certificate assumes neither an execution trace nor computed-factor correctness.
:::

## Not yet presented

This page presents the reviewed exact unpivoted program. Symmetric pivoting with $1\times1$ and $2\times2$ diagonal blocks and rounded LDL analysis need their own implementation connections.


## Mathematical method

{{ generated:mathematical-method }}
