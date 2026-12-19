---
uid: 6f7b0ed6-2e8e-5e8d-b9cf-7c2c40ecef0f
kind: implementation
id: dense-schur-elementary
algorithm: qr-iteration
title: Dense Schur with elementary disk sampling
summary: Computes every disk perturbation from two uniform tape words with rounded real scalar arithmetic.
status: ready
requires_certificate: NLAlib.Schur.ElementarySampling.disk_wp_model
implementation_declarations:
- NLAlib.Schur.ElementarySampling.schur
arithmetic_models:
- id: elementary
  title: Relative real elementary functions with indices and tape reads
  requires_program: NLAlib.Schur.ElementarySampling.schur
  guarantees: >-
    [Real elementary functions](/explore/operation-models/real-elementary-functions/#relative-elementary-functions) supply real scalar arithmetic, sine and cosine with unit roundoff $u$. [Real scalar arithmetic with indices](/explore/operation-models/scalar-index/#scalar-index-relative) supplies the index operations and their prices. The shared tape-read operation copies one stored word for one op.
---

::: implementation
schema: implementation/v1
id: schur-sampler
label: Main theorem
title: Accuracy of each reached disk perturbation
procedure:
  input:
  - name: $\mathbf{A}$
    type: Dense complex matrix of order $N=n+1$
  - name: $\delta$
    type: Tolerance, $0<\delta\le1$
  - name: $\varphi$
    type: Failure budget, $0<\varphi\le1$
  - name: Parameters
    type: $n_r$ regularization words and $n_q$ QR words. The dimensions supply shift degree $k$, outer cap $F$ and small-block
      cap $T$.
  output:
  - name: $\widehat{\mathbf{T}}$
    type: Schur factor in the matrix buffer
  - name: $\widehat{\mathbf{U}}$
    type: Schur-vector accumulator
  - name: Status
    type: One status word
  algorithm: |-
    ```text
    input: A of order N = n + 1; parameter words P, computed from (n, delta, phi)
    s := fl(||A||_F)
    if s is not positive:                      (only A = 0)
        U := I; Fl := 0; stop
    A := fl(A * fl(1 / s))
    A := A + fl(gamma / sqrt N) G              G complex Gaussian, from the Gaussian stream
    U := I
    (A, U) := Hessenberg reduction of A, with its rotations replayed on U
    (A, U, Fl) := rounded shifted QR in Schur mode on (A, U), with a small-block Schur solver
    A := fl(s A)
    output: T^ in the matrix buffer, U^, the flag Fl
    ```

    At each disk call with stored radius $r$, read the next two uniform words $a,v$ on the selected stream. Compute $b=\mathrm{fl}(r\,\mathrm{fl}(\sqrt a))$ and $t=\mathrm{fl}(v+v)$. Store $\mathrm{fl}(b\,\mathrm{cosPi}(t))$ and $\mathrm{fl}(b\,\mathrm{sinPi}(t))$ as two real coordinates.
  algorithm_sources:
  - decl:NLAlib.Schur.ElementarySampling.schur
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
