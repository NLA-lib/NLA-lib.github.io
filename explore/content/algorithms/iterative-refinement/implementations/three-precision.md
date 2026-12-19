---
uid: c8c5d71e-92c8-5479-acb1-a9c0ab09856b
kind: implementation
id: three-precision
algorithm: iterative-refinement
title: Cholesky refinement in three precisions
summary: A fixed scalar program that factors at one precision, computes residuals at a second and updates at a third, certified for stored positive definite matrices.
status: ready
sections_collapsed: true
order: 1
library_algorithm: iterative-refinement-three-precision
library_results: false
arithmetic_models:
- id: three-precisions
  analyses: [iterative-refinement/bounds]
  custom_model: true
  guarantees: >-
    Scalar arithmetic has standard relative error at the factorization, working and residual precisions. Widening is exact. Narrowing has relative error bounded by the destination unit roundoff.
  title: Standard rounding at three precisions
search_aliases:
- mixed-precision Cholesky refinement
- three-precision program
- IR3 Cholesky
---

This is the library's mixed-precision program. Every arithmetic operation is a scalar operation at one of three precision tags, conversions between precisions are explicit operations, and the matrix is stored and read by the program. No operation is an oracle.

::: implementation
schema: implementation/v1
id: refinement-guarantee
label: Main theorem
title: Forward error of three-precision Cholesky refinement
procedure:
  input:
  - name: $\mathbf A$
    type: Stored positive definite $n\times n$ matrix in column-major order
  - name: $\mathbf b,\mathbf x_0$
    type: Working-precision vectors of length $n$
  - name: $k$
    type: Number of refinement steps
  output:
  - name: $\hat{\mathbf x}$
    type: Final iterate in buffer 2, overwriting $\mathbf x_0$
  algorithm: |
    ```text
    input: A (n x n, positive definite), b, x, stored at the working precision
    L := A narrowed to precision F
    L := Cholesky(L), left-looking, in place, at precision F
    A_R := A, b_R := b, widened to precision R
    repeat k times:
        x_R := x widened to precision R
        r_R := b_R - A_R x_R, at precision R
        r   := r_R narrowed to precision W
        d   := r narrowed to precision F
        solve L y = d, then L^T d = y, in place, at precision F
        d_W := d widened to precision W
        x   := x + d_W, at precision W
    output: x
    ```
  algorithm_sources:
  - decl:NLAlib.LinearSystems.Refinement.Rounded.solve
work:
  cost: |
    Each scalar operation, cast and structural instruction costs one. The bound includes factorization and all $k$ refinement steps.
  operations:
  - name: Total work and sequential span
    count: $\le 52n^3+104n^2k+97n^2+125nk+38n+113k+119$
    unit: instructions
    guarantee: Factorization is cubic in the order $n$. Each step adds two triangular solves, a residual and an update,
      with quadratic work in $n$.
space:
  peak_memory: Supplied payload plus peak scratch in modeled cells.
  storage:
  - name: Abstract cell
    parts:
    - name: Supplied matrix and vectors
      count: $n^2+2n$ cells
    - name: Peak scratch
      count: '`staticPeak resources program d`'
      details: Captures the temporary buffers simultaneously live in the scalar program. All three precisions use the
        same cell charge.
evidence:
  cost_sources:
  - decl:NLAlib.LinearSystems.Refinement.Rounded.Certification.eval_countPoly_program
  - decl:NLAlib.LinearSystems.Refinement.Rounded.Certification.operationCount
result:
  assumptions: |
    Scalar operations at the factorization, working and residual precisions satisfy the standard relative-error model with unit roundoffs $u_f,u,u_r$. Widening from factorization to working and from working to residual precision is exact. Narrowing in the reverse directions has relative error at most the destination roundoff. These are assumptions on the machines for all operands.

    Let $\kappa=\kappa_2(\mathbf A)$ and $(n+1)u_r<1$. Write $\gamma_m(u_r)=(1-u_r)^{-m}-1$. At an admitted size, require
    $$\theta=48(n+1)^2\kappa u_f\le 1,\qquad \eta=(1+u)(n+1)\gamma_{n+1}(u_r),$$
    $$\varphi=(1+u)(\theta+(1+\theta)\kappa(u+\eta))<1,\qquad \xi=(1+u)(1+\theta)2\kappa\eta+u.$$
    For positive orders the size check requires the same smallness and contraction conditions at condition number one.
  accuracy: |
    The program completes all $k$ steps, with positive computed pivots, and for every solution $\mathbf A\mathbf x_\star=\mathbf b$ its stored output satisfies
    $$\|\mathbf{x}_\star-\hat{\mathbf{x}}\|\le\varphi^k\|\mathbf{x}_\star-\mathbf{x}_0\|+\frac{\xi}{1-\varphi}\|\mathbf{x}_\star\|.$$

    For a finite machine, the same output and work bounds hold when the primitive contracts and bounds check hold and the machine supplies the certified payload and source-instruction budgets.
models:
  three-precisions:
    contract:
      model_note: Factorization, working arithmetic and residual evaluation use separate precision parameters. A single
        relative-error parameter would lose the stated guarantee.
    result:
      sources:
      - result:three-precision-iterative-refinement
::: end-implementation

## @analysis Related statements

{{ statement:three-precision-iterative-refinement }}

{{ statement:cholesky-backward-error }}

{{ statement:nlalib-computation-norm-inv-mulvec-sub-le-of-ischoltrace }}

The bound is normwise in the 2-norm. Its condition on $u_f$ carries a factor $(n+1)^2$ and its limiting term a factor of order $(n+1)^2\kappa u_r$; neither constant is claimed to be sharp.

## @background

{{ generated:mathematical-method }}

## @coverage

- LU with pivoting, for matrices that are not positive definite.
- Concrete IEEE formats, overflow and underflow, and byte widths per precision.
- A stopping test, componentwise bounds with $\operatorname{cond}(\mathbf{A},\mathbf{x})$, and the backward-error results of Carson and Higham.
