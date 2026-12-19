---
uid: 156393ee-98e4-543f-bb80-b019cc9c899e
kind: implementation
id: three-operations
algorithm: iterative-refinement
title: Residual, solve and update as operations
summary: One fixed loop over three vector operations, each with its own accuracy, certified for an unstored matrix.
status: ready
sections_collapsed: true
order: 2
library_algorithm: iterative-refinement
library_results: false
arithmetic_models:
- id: operation-accuracies
  analyses: [iterative-refinement/bounds]
  custom_model: true
  title: Prescribed accuracy of each operation
search_aliases:
- certified iterative refinement
- refinement routine
---

This page describes the library's certified refinement program. The residual, the correction solve and the update are operations of the model, each with its own accuracy contract, so each may be implemented in a different precision. The program performs no scalar arithmetic of its own, so its theorem applies to any implementation of the three operations. The [three-precision program](/explore/algorithms/iterative-refinement/implementations/three-precision/) is one such implementation, in scalar arithmetic.

::: implementation
schema: implementation/v1
id: refinement-guarantee
label: Main theorem
title: Forward error of refinement with three vector operations
procedure:
  input:
  - name: $\mathbf A$
    type: Invertible matrix accessed through the residual and correction-solve operations
  - name: $\mathbf b,\mathbf x_0$
    type: Vectors of length $n$, with two additional blank vectors of the same length
  - name: $k$
    type: Number of refinement steps
  output:
  - name: $\hat{\mathbf x}$
    type: Final iterate in buffer 1, overwriting $\mathbf x_0$
  algorithm: |
    ```text
    input: right-hand side b; start x (updated in place); scratch r, d, all of length n
    repeat k times:
        r := residual(b, x)
        d := solve(r)
        x := update(d, x)
    output: x
    ```
  algorithm_sources:
  - decl:NLAlib.LinearSystems.Refinement.solve
work:
  cost: |
    Each call and structural instruction has unit weight. The work and sequential span are at most $25k+15$; the scalar work inside the two oracles is outside this bound.
  operations:
  - name: Residual
    contract: true
    count: $k$
    unit: residual calls
    guarantee: $\|\mathbf b-\mathbf A\mathbf x-\mathbf r\|\le\zeta\|\mathbf b-\mathbf A\mathbf x\|+\eta(\|\mathbf b\|+\|\mathbf
      A\|_2\|\mathbf x\|)$.
  - name: Correction solve
    contract: true
    count: $k$
    unit: solve calls
    guarantee: $\|\mathbf A^{-1}\mathbf r-\mathbf d\|\le\theta\|\mathbf A^{-1}\mathbf r\|$.
  - name: Update
    contract: true
    count: $k$
    unit: update calls
    guarantee: $\|\mathbf x+\mathbf d-\mathbf x^\prime\|\le\varepsilon\|\mathbf x+\mathbf d\|$.
space:
  storage:
  - name: Abstract cell
    count: $4n$ cells
    parts:
    - name: Right-hand side and in-place iterate
      count: $2n$ cells
    - name: Supplied residual and correction buffers
      count: $2n$ cells
  memory_notes: The two blank work vectors are resident from launch. The tree allocates no scratch, and the model charges
    zero workspace for its primitive calls. The matrix is supplied through the two oracles.
evidence:
  cost_sources:
  - decl:NLAlib.LinearSystems.Refinement.Certification.eval_countPoly_program
  - decl:NLAlib.LinearSystems.Refinement.Certification.operationCount
result:
  assumptions: |
    At an admitted size, each residual, correction solve and update must meet the contract in the operation table. The four error allowances are nonnegative. With $\kappa=\kappa_2(\mathbf A)$, require
    $$\varphi=(1+\varepsilon)(\theta+(1+\theta)\kappa(\zeta+\eta))<1,\qquad \xi=(1+\varepsilon)(1+\theta)2\kappa\eta+\varepsilon.$$
  accuracy: |
    The program returns after $k$ steps. For every solution $\mathbf A\mathbf x_\star=\mathbf b$, the stored iterate satisfies
    $$\|\mathbf{x}_\star-\hat{\mathbf{x}}\|\le\varphi^k\|\mathbf{x}_\star-\mathbf{x}_0\|+\frac{\xi}{1-\varphi}\|\mathbf{x}_\star\|.$$

    For a finite machine, the same output and work bounds hold when the primitive contracts and bounds check hold and the machine supplies the certified payload and source-instruction budgets.
models:
  operation-accuracies:
    contract:
      model_note: Residual evaluation, correction solve and update each have a supplied accuracy contract. The correction
        solve accepts a general system; the catalog triangular solve has a different domain.
    result:
      sources:
      - decl:NLAlib.LinearSystems.Refinement.Certification.algorithm_checked
::: end-implementation

## @analysis Related statements

{{ statement:nlalib-linearsystems-refinement-certification-algorithm-checked }}

The condition $\varphi<1$ is part of the admitted inputs. The stored iterates form a [refinement run](/explore/algorithms/iterative-refinement/analyses/bounds/), so every theorem about a run applies to them.

## @background

{{ generated:mathematical-method }}

## @coverage

- A stopping test, and the backward-error results of Carson and Higham.
