---
kind: statement
id: software-reference-solve-residual
uid: 6252d045-864a-55a8-a2d0-3af6942e02c3
---

::: theorem decl:NLAlib.Fortran.Lu.Solve.reference_solve_residual name="Factor-and-solve with the scalar substitution backend"
Let the physical input views encode $\mathbf{A}\in\mathbb{Q}^{n\times n}$ and $\mathbf{B}\in\mathbb{Q}^{n\times r}$. Require $u\ge0$ for the computed LU operations and $0\le v<1$ for the executed substitution operations, with the respective relative rounding bounds on their reached operands. Require LU status zero, a valid solve flag and legal signed indices on nonempty calls. The driver uses the physical pivot, swap, scaling and rank-one update bindings for DGETF2, the generated DLASWP and the scalar triangular kernel for DGETRS. Both triangular passes have coefficient $\eta=(1-v)^{-n}-1$ in the following bounds.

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
