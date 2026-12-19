---
uid: c717345b-37d7-5bad-b265-fe43bdada026
kind: implementation
id: batched
algorithm: hutchpp
title: Hutch++ in two forward passes
summary: Combine the basis and the projected probes in one second request.
status: ready
order: 5
requires_certificate: NLAlib.HutchPlusPlus.Oracle.estimate_oracleCost
implementation_declarations:
- NLAlib.HutchPlusPlus.Oracle.estimate
- NLAlib.HutchPlusPlus.estimateRoutineWith
- NLAlib.HutchPlusPlus.estimateWith
- NLAlib.HutchPlusPlus.prepareWith
- NLAlib.HutchPlusPlus.sketchWith
- NLAlib.HutchPlusPlus.Oracle.batch
- NLAlib.HutchPlusPlus.finishWith
- NLAlib.HutchPlusPlus.projectProbes
- NLAlib.HutchPlusPlus.evaluateWith
- NLAlib.HutchPlusPlus.accumulate
- NLAlib.HutchPlusPlus.combineTrace
arithmetic_models:
- id: exact
  analyses: [hutchpp/bounds]
  title: Exact real arithmetic with batched matrix access
  guarantees: Only the batched oracle reads $\mathbf{A}$. Sampling, basis construction and contractions use local operations.
---

::: implementation
schema: implementation/v1
id: batched-execution
label: Main theorem
title: Hutch++ in two forward passes
procedure:
  input:
  - name: $\mathbf{A}$
    type: Hidden real $n\times n$ matrix
  - name: $\mathbf{S}$
    type: $n\times k$ sketch drawn from the tape
  - name: $\mathbf{G}$
    type: $n\times\ell$ residual probes drawn next
  output:
  - name: $t$
    type: Scalar trace estimate
  algorithm: Query $\mathbf{A}\mathbf{S}$ and form a basis $\mathbf{Q}$ with modified Gram–Schmidt, keeping zero slots
    for dependent columns. Project the probes to form $\mathbf{W}=(\mathbf{I}-\mathbf{Q}\mathbf{Q}^{\mathsf{T}})\mathbf{G}$.
    Submit $[\mathbf{Q}\;\mathbf{W}]$ in a single forward batch and contract the returned columns with their inputs.
  algorithm_sources:
  - decl:NLAlib.HutchPlusPlus.Oracle.estimate
  - decl:NLAlib.HutchPlusPlus.estimateRoutineWith
  - decl:NLAlib.HutchPlusPlus.estimateWith
  - decl:NLAlib.HutchPlusPlus.prepareWith
  - decl:NLAlib.HutchPlusPlus.sketchWith
  - decl:NLAlib.HutchPlusPlus.Oracle.batch
  - decl:NLAlib.HutchPlusPlus.finishWith
  - decl:NLAlib.HutchPlusPlus.projectProbes
  - decl:NLAlib.HutchPlusPlus.evaluateWith
  - decl:NLAlib.HutchPlusPlus.accumulate
  - decl:NLAlib.HutchPlusPlus.combineTrace
models:
  exact:
    contract:
      model_note: Only the batched oracle reads $\mathbf{A}$. Sampling, basis construction and contractions use local
        operations.
      certified_model:
        profile: blas-batched-indexed
        algorithm: NLAlib.HutchPlusPlus.Oracle.Certification.algorithm
      operation_guarantees: Charge $2n$ per dot product or axpy, $n$ per scaling and one per scalar arithmetic operation
        or square root. Exclude tests, constants, dimension conversion, sampling, copies and oracle work.
    work:
      cost: There are $p=k(k-1)/2+k\ell$ projections, each costing $4n+1$. Normalizations cost at most $k(3n+1)$. The
        contractions and final division and addition cost $(k+\ell)(2n+1)+2$.
      operations:
      - name: Passes
        count: $2$
        guarantee: The first response determines both blocks of the second request. An empty first batch still counts.
      - name: Forward products
        count: $2k+\ell$
        guarantee: The submitted widths are $k$ and $k+\ell$.
      - name: Adjoint products
        count: $0$
        guarantee: Both requests are forward.
      - name: Local arithmetic
        count: $p(4n+1)+k(3n+1)+(k+\ell)(2n+1)+2$
        guarantee: Upper bound including all normalizations.
    space:
      storage:
      - name: Output entries
        count: $1$
        details: The estimate.
      - name: Peak scratch entries
        count: $2n(k+\ell)+2$
        details: Explicit real cells, excluding primitive workspace.
      memory_notes: The driver retains the concatenated inputs and images with two scratch scalars. The shared interface
        has a zero-length data operand. It stores no entries of $\mathbf{A}$.
    evidence:
      cost_sources:
      - decl:NLAlib.HutchPlusPlus.Oracle.estimate_oracleCost
      - decl:NLAlib.MGS.factor
      - decl:NLAlib.MGS.reduce
      - decl:NLAlib.Ops.ColumnProducts.sum
      - decl:NLAlib.Ops.Count.oracleCost_le_of_evalCounted
      - decl:NLAlib.Ops.exec_within
    result:
      assumptions: Use exact local kernels, tape draws and a forward oracle of the declared dimension. Take $\ell>0$
        for the averaged estimate. No full-rank hypothesis is required.
      accuracy: |-
        The returned value on the two tape windows is
        $$
        t=\operatorname{tr}(\mathbf{Q}^{\mathsf{T}}\mathbf{A}\mathbf{Q})+
        \frac{1}{\ell}\operatorname{tr}(\mathbf{W}^{\mathsf{T}}\mathbf{A}\mathbf{W}).
        $$
      finite_execution:
        source: decl:NLAlib.HutchPlusPlus.Oracle.Certification.run_checked
        statement: The checked program terminates with the stated output under its model contracts. For a finite backend,
          size admission, legal initial words, the primitive contracts and sufficient payload and instruction limits
          give the same guarantee. The program budget includes control and workspace at the supplied prices.
      sources:
      - decl:NLAlib.HutchPlusPlus.Oracle.estimate_meets
      - decl:NLAlib.HutchPlusPlus.estimateRoutineWith_meets
      - decl:NLAlib.HutchPlusPlus.specWith
      - decl:NLAlib.HutchPlusPlus.Oracle.hidden_self
      - decl:NLAlib.hutchpp
::: end-implementation

{{ generated:implementation-source }}
