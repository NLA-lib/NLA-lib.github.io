---
kind: statement
id: software-linked-solve-residual
uid: 40833525-c10f-528f-add4-ac5705cd971a
---

::: theorem decl:NLAlib.Fortran.Lu.Solve.linked_solve_residual name="Residual after unblocked factorization and solve"
Start with a valid square DGETF2 factorization using roundoff $u$, an initialized matrix of right-hand sides $\mathbf{B}\in\mathbb{Q}^{n\times r}$, and a valid DGETRS transpose flag. Require the generated factorization to finish with `INFO = 0` and the signed indices to fit for nonempty calls. The supplied DTRSM operations must implement the physical call contract and have the stated componentwise triangular error on the two right-hand sides actually reached. The generated DLASWP runs on the physical pivot log.

Let $\mathbf{L},\mathbf{U}$ be the returned factors and $\mathbf{Q}$ their chronological row permutation. Let $\mathbf{E}$ be the componentwise LU allowance for $|\mathbf{Q}\mathbf{A}-\mathbf{L}\mathbf{U}|$. For two successive triangular solves with factors $\mathbf{F},\mathbf{G}$, error coefficients $\eta_1,\eta_2$, intermediate result $\mathbf{Y}$ and last triangular result $\mathbf{Z}$, define

$$\begin{aligned}
\mathcal{B}&=\mathbf{H}|\mathbf{Z}|+\eta_1|\mathbf{F}|\,|\mathbf{Y}|\\
&\quad+|\mathbf{F}|\bigl(\eta_2|\mathbf{G}|\,|\mathbf{Z}|\bigr).
\end{aligned}$$

In the normal solve, $\mathbf{L}$ receives $\mathbf{Q}\mathbf{B}$ and $\mathbf{U}$ receives $\mathbf{Y}$. Use $\mathbf{H}=\mathbf{E}$, $\mathbf{F}=\mathbf{L}$, $\mathbf{G}=\mathbf{U}$ and the corresponding lower and upper solve coefficients in $\mathcal{B}$. The stored answer is $\mathbf{X}=\mathbf{Z}$, with

$$|\mathbf{B}-\mathbf{A}\mathbf{X}|\le\mathbf{Q}^{\mathsf{T}}\mathcal{B}.$$

For either real transpose flag, $\mathbf{U}^{\mathsf{T}}$ receives $\mathbf{B}$ and $\mathbf{L}^{\mathsf{T}}$ receives $\mathbf{Y}$. Use $\mathbf{H}=\mathbf{E}^{\mathsf{T}}$, $\mathbf{F}=\mathbf{U}^{\mathsf{T}}$, $\mathbf{G}=\mathbf{L}^{\mathsf{T}}$ and the corresponding transposed-solve coefficients in $\mathcal{B}$. The routine stores $\mathbf{X}=\mathbf{Q}^{\mathsf{T}}\mathbf{Z}$, with

$$|\mathbf{B}-\mathbf{A}^{\mathsf{T}}\mathbf{X}|\le\mathcal{B}.$$

Each inequality is entrywise for every right-hand side. The routine returns the factor and solve memories with zero status, preserves the factor and pivot buffers and the RHS padding, and writes the computed solution into the active RHS cells.
:::
