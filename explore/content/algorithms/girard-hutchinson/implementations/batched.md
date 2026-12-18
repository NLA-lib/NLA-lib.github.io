---
uid: 3ddf4064-f926-5f80-8e44-6c0b27b09777
kind: implementation
id: batched
algorithm: girard-hutchinson
title: Streaming Girard–Hutchinson with a matrix oracle
summary: Accumulate quadratic forms one probe at a time.
status: ready
order: 5
requires_certificate: NLAlib.Ops.Examples.Batched.traceSum_oracleCost
implementation_declarations:
- NLAlib.Ops.Examples.Batched.traceSum
- NLAlib.Ops.Examples.hutchRoutine
- NLAlib.Ops.Examples.hutch
- NLAlib.Ops.Examples.Batched.route
- NLAlib.Ops.BatchedOperatorOp.matvec
- NLAlib.Ops.SingletonOracle.column
arithmetic_models:
- id: exact
  analyses: [girard-hutchinson/bounds]
  custom_model: true
  title: Exact real arithmetic with batched matrix access
  guarantees: The probes are non-adaptive. Their values come entirely from the tape. The streaming implementation still requests each product separately.
---

::: implementation
schema: implementation/v1
id: batched-execution
label: Main theorem
title: Streaming Girard–Hutchinson with a matrix oracle
procedure:
  input:
  - name: $\mathbf{A}$
    type: Hidden real $n\times n$ matrix
  - name: $N$
    type: Number of probes
  - name: $s_0$
    type: Initial value of the accumulator
  output:
  - name: $s_N$
    type: Updated accumulator
  algorithm: For each tape probe $\mathbf{g}_i$, submit one forward request for $\mathbf{A}\mathbf{g}_i$. Add the dot
    product of the probe and its image to the accumulator. Reuse the same two vectors for the next probe.
  algorithm_sources:
  - decl:NLAlib.Ops.Examples.Batched.traceSum
  - decl:NLAlib.Ops.Examples.hutchRoutine
  - decl:NLAlib.Ops.Examples.hutch
  - decl:NLAlib.Ops.Examples.Batched.route
  - decl:NLAlib.Ops.BatchedOperatorOp.matvec
  - decl:NLAlib.Ops.SingletonOracle.column
models:
  exact:
    contract:
      model_note: The probes are non-adaptive. Their values come entirely from the tape. The streaming implementation
        still requests each product separately.
      model_definition: One width-one batch costs one pass and one product. Price a dot at $2n$ and a scalar addition
        at one. Exclude random generation and work inside the oracle.
    work:
      cost: Each probe uses one dot and one addition. An optional final division is outside the routine.
      operations:
      - name: Passes
        count: $N$
        guarantee: One per probe.
      - name: Forward products
        count: $N$
        guarantee: One column in each request.
      - name: Adjoint products
        count: $0$
        guarantee: No transpose access.
      - name: Local arithmetic
        count: $N(2n+1)$
        guarantee: Accumulation only.
    space:
      storage:
      - name: Output entries
        count: $1$
        details: The accumulator.
      - name: Peak scratch entries
        count: $2n+1$
        details: Excludes primitive workspace.
      memory_notes: Two probe-sized buffers and a temporary scalar suffice. The input accumulator is overwritten.
    evidence:
      cost_sources:
      - decl:NLAlib.Ops.BatchedOperatorOp.matvec_oracleCost
      - decl:NLAlib.Ops.Examples.Batched.traceSum_oracleCost
      - decl:NLAlib.Ops.Examples.hutchCount
      - decl:NLAlib.Ops.Examples.hutchPeak
      - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
      - decl:NLAlib.Ops.exec_within
    result:
      assumptions: Use the exact random and vector kernels with $Nn$ tape entries. The execution identity holds for every
        tape.
      accuracy: |-
        The result is
        $$
        s_N=s_0+\sum_{i=1}^N\mathbf{g}_i^\top\mathbf{A}\mathbf{g}_i.
        $$
        For the usual estimate start at zero and divide by $N>0$ after the routine returns.
      sources:
      - decl:NLAlib.Ops.BatchedOperatorOp.matvec_meets
      - decl:NLAlib.Ops.Examples.Batched.traceSum_meets
      - decl:NLAlib.Ops.Examples.Batched.randLin
      - decl:NLAlib.Ops.Examples.hutchRel
::: end-implementation

{{ generated:implementation-source }}
