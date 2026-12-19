---
uid: 1659332b-27a0-5218-87c4-03da3bc65b60
kind: implementation
id: exact-linear
algorithm: hutchpp
title: Hutch++ with exact operator products
summary: Compute a trace estimate from the actual sketch and probe words consumed by a counted Ops run.
status: ready
sections_collapsed: true
arithmetic_models:
- id: exact-linear
  analyses: [hutchpp/bounds]
  guarantees: >-
    The operator product returns the exact linear action on its input vector. Scalar and vector primitives return exact values, comparisons agree with the decoded ordering and each draw reads the designated tape entry.
  title: Exact scalar, vector and operator primitives
---

::: implementation
schema: implementation/v1
id: estimate
label: Main theorem
title: Stored Hutch++ estimate and its execution cost
procedure:
  input:
  - name: $\mathbf A$
    type: Square real or complex operator of order $n$
    details: The model decodes the operator from $D$ supplied words. This permits an empty data block for a fixed oracle,
      a column-major matrix, or values at specified coordinates.
  - name: $k,\ell$
    type: Sketch width and positive probe count
  - name: Sample tape
    type: A selected stream with consecutive sketch and probe windows
  output:
  - name: Trace estimate
    type: One scalar in buffer 1
    details: The tape cursor advances by $n(k+\ell)$ words.
  algorithm: |
    Read a sketch $\mathbf{S}$ of size $n\times k$ and probes $\mathbf{G}$ of size $n\times\ell$. Apply $\mathbf{A}$ to the sketch columns and perform rank-revealing modified Gram–Schmidt. With $\mathbf{Q}$ the resulting columns (zeros for dependent columns), project the probes to $\mathbf{H}=(\mathbf{I}-\mathbf{Q}\mathbf{Q}^{\mathsf{H}})\mathbf{G}$. Return
    $$\sum_{j=1}^k \mathbf{q}_j^{\mathsf{H}}\mathbf{A}\mathbf{q}_j+\ell^{-1}\sum_{j=1}^\ell \mathbf{h}_j^{\mathsf{H}}\mathbf{A}\mathbf{h}_j.$$
  algorithm_sources:
  - decl:NLAlib.HutchPlusPlus.estimateProgram
work:
  cost: |
    Under unit charges for primitives and structural instructions, work and sequential span are at most
    $$230+155k+71\ell+38k\ell+6nk+6n\ell+38k^2.$$
  operations:
  - name: Operator products
    primitive: matvec
    oracle: matvec calls
    count: $2k+\ell$
    guarantee: Apply the declared operator to each sketch column, basis column and projected probe. Each such product
      counts as one primitive.
  other_work:
    count: $O(1+k^2+k\ell+n(k+\ell)+k+\ell)$ other instructions
    guarantee: Each remaining primitive or structural instruction has unit charge, including abstract vector operations.
      This bound follows from the unit-instruction budget above after excluding the operator calls.
space:
  peak_memory: $\le D+1+2n(k+\ell)+2+w$ modeled cells.
  storage:
  - name: Abstract cell
    parts:
    - name: Resident operator data and output slot
      count: $D+1$ cells
    - name: Peak scratch including primitive workspace
      count: $\le 2n(k+\ell)+2+w$ cells
result:
  assumptions: |
    Use the exact scalar, vector, comparison, sampling and operator-product contracts. Each primitive uses at most $w$ cells of workspace. The deterministic statement holds for every tape and permits a rank-deficient sketch.
  accuracy: |
    The computation completes and its stored scalar equals the Hutch++ estimator for the sketch and probes actually read. On a finite machine the same conclusion holds when the backend meets the primitive contracts, the bounds check succeeds, and the supplied payload and instruction budgets cover the certificate.
models:
  exact-linear:
    contract:
      model_note: The real specialization uses the [stored matrix–vector model](/explore/operation-models/stored-matvec/)
        with caller-supplied prices. The [Lean certificate](/explore/library/declarations/NLAlib.HutchPlusPlus.Certification.algorithm/)
        also admits complex data and uses Hermitian products in that case.
    evidence:
      cost_sources:
      - decl:NLAlib.HutchPlusPlus.Certification.eval_countPoly_estimateProgram
      - decl:NLAlib.HutchPlusPlus.Certification.staticPeak_estimateProgram_le
      - decl:NLAlib.HutchPlusPlus.Certification.initialBytes_problem
    result:
      sources:
      - decl:NLAlib.HutchPlusPlus.Certification.estimate_checked
::: end-implementation

## @analysis Gaussian trace accuracy

For a real input, take independent standard Gaussian matrices for the two tape windows. Fix a comparison rank $r$, a tolerance $t\ge0$, and $\delta>0$. The positive sketch width must meet the library's Gaussian embedding threshold for rank $r$, distortion $1/2$ and failure allowance $\delta/2$. Write $\mathbf{E}=\mathbf{A}-\mathbf{A}_r$ for the truncated-SVD residual, $K$ for the Gaussian range-finder factor and $c$ for the Hanson–Wright constant. The probability that the certified execution fails its resource, output or strict trace-accuracy condition $|v-\operatorname{tr}\mathbf{A}|<t$ is at most
$$\delta+2\exp\!\left(-c\min\!\left\{\frac{\ell t^2}{K\|\mathbf{E}\|_F^2},\frac{\ell t}{\sqrt K\,\|\mathbf{E}\|_F}\right\}\right).$$

The probability theorem uses the packed Gaussian tape and the reference execution. [Lean probability theorem](/explore/library/declarations/NLAlib.HutchPlusPlus.Certification.measureReal_not_accepts_le_of_hasLaw_gaussianMatrix/)
