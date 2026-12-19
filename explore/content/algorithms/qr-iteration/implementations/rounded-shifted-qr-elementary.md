---
uid: 86079a23-4d1e-539d-b393-3bac3bc4104a
kind: implementation
id: rounded-shifted-qr-elementary
algorithm: qr-iteration
title: Hessenberg shifted QR with elementary disk sampling
summary: Computes every disk perturbation from two uniform tape words with rounded real scalar arithmetic.
status: ready
requires_certificate: NLAlib.Schur.ElementarySampling.disk_wp_model
implementation_declarations:
- NLAlib.Schur.ElementarySampling.shiftedQR
arithmetic_models:
- id: elementary
  analyses: [qr-iteration/bounds]
  title: Relative real elementary functions with indices and tape reads
  requires_program: NLAlib.Schur.ElementarySampling.shiftedQR
  guarantees: >-
    [Real elementary functions](/explore/operation-models/real-elementary-functions/#relative-elementary-functions) supply real scalar arithmetic, sine and cosine with unit roundoff $u$. [Real scalar arithmetic with indices](/explore/operation-models/scalar-index/#scalar-index-relative) supplies the index operations and their prices. The shared tape-read operation copies one stored word for one op.
---

::: implementation
schema: implementation/v1
id: shiftedqr-sampler
label: Main theorem
title: Accuracy of each reached disk perturbation
procedure:
  input:
  - name: $\mathbf{H}$
    type: Complex upper Hessenberg matrix of order $N=n+1$
  - name: $B,\Gamma,\Sigma$
    type: Conditioning, separation and norm bounds used to prepare the parameter words.
  - name: $\delta,\varphi$
    type: Backward-error tolerance and failure budget used to prepare the parameter words.
  - name: Parameters
    type: Stored threshold and $n_p$ precomputed words. The dimensions supply shift degree $k$, outer iteration cap $F$
      and small-block cap $T$.
  - name: $\mathbf{U}_0$
    type: Initial accumulator
  output:
  - name: Matrix
    type: Updated matrix buffer, exactly upper triangular on success
  - name: Accumulator
    type: Updated Schur-vector matrix
  - name: Status
    type: Failure flag
  algorithm: |-
    Scan the deflation worklist, solve terminal blocks, and apply regularized Ritz and exceptional shifts to larger blocks. Replay committed rotations on the couplings and accumulator.

    ```text
    set the failure word to 0 and enqueue the full matrix
    for at most 2N rounds, while a block remains:
        copy the next block to the work matrix
        if its order is at most k:
            solve it with the small-block Schur solver
            store its triangular factor
            apply its Schur vectors to the couplings and accumulator
        otherwise:
            run at most F decoupling rounds and log committed rotations
            scan the bottom k subdiagonal entries against threshold t
            if decoupling failed or no entry passes: flag failure and stop
            replay the rotations on the couplings and accumulator
            zero the passing entry, write back and enqueue both children
    if blocks remain: flag failure
    ```

    At each disk call with stored radius $r$, read the next two uniform words $a,v$ on the selected stream. Compute $b=\mathrm{fl}(r\,\mathrm{fl}(\sqrt a))$ and $t=\mathrm{fl}(v+v)$. Store $\mathrm{fl}(b\,\mathrm{cosPi}(t))$ and $\mathrm{fl}(b\,\mathrm{sinPi}(t))$ as two real coordinates.
  algorithm_sources:
  - decl:NLAlib.Schur.ElementarySampling.shiftedQR
  - decl:NLAlib.Schur.ElementarySampling.table
  - decl:NLAlib.Schur.ElementarySampling.disk
models:
  elementary:
    work:
      cost: Let $J$ be the priced static instruction count of the linked program at the input dimensions. It includes
        control and address calculations.
      operation_measure: work
      operations:
      - name: Total work
        total: true
        count: $\le J$
        unit: ops
        guarantee: The bound holds on each execution.
        operations:
        - name: Linked program instructions
          charge: instructions
          count: $\le J$
          unit: ops
          guarantee: Each disk sample contributes $7+w_{\cos\pi}+w_{\sin\pi}$ ops before bookkeeping. This includes two
            tape reads, one square root, one addition, three multiplications, one cosPi and one sinPi.
    space:
      peak_memory: $\le S+2$ real scratch cells
      storage:
      - name: Original scratch budget
        count: $S$ cells
        details: Includes simultaneous caller and callee scratch in the original program.
      - name: Extra sampler scratch
        count: $\le 2$ cells
        details: Sequential disk calls reuse these cells.
      memory_notes: Here $S$ is the original program's static scratch bound at the same dimensions. Caller buffers are
        unchanged.
    evidence:
      cost_sources:
      - decl:NLAlib.Schur.ElementarySampling.primitiveWork_disk
      - decl:NLAlib.Schur.ElementarySampling.stmtCost_disk
      - decl:NLAlib.Schur.ElementarySampling.exec_resources
    result:
      assumptions: Fix a reached disk call with radius $r$, stored words $a,v$ in the unit interval and unit roundoff
        $0\le u\le1$.
      accuracy: The sampler consumes two words. Its complex output $z$ satisfies $|z-r\sqrt a\,e^{2\pi i v}|\le 2(15+2\pi)u|r|$.
        For independent uniform words, the reference point is uniform on the disk. The whole-solver backward-error and
        failure-probability bounds are open for this implementation.
      sources:
      - decl:NLAlib.Schur.ElementarySampling.disk_wp_model
      - decl:NLAlib.Schur.ElementarySampling.norm_diskValue_sub_le
      - decl:NLAlib.Schur.ElementarySampling.measureReal_diskValue_bad_le
      - decl:NLAlib.Ops.ElementaryTape.model
::: end-implementation

{{ generated:implementation-source }}
