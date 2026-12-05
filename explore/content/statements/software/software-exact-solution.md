---
kind: statement
id: software-exact-solution
uid: cc38f9f4-18ea-541e-9047-0b9bd6e8e6fe
---

::: theorem decl:NLAlib.Fortran.Lu.Solve.SolveOutput.exact_solution name="Zero-error factor and solve output"
Suppose $\mathbf{X}$ is the decoded RHS result described by a successful factor-and-solve output with factorization unit roundoff zero and both triangular error coefficients zero. For every stored right-hand side,

$$\begin{aligned}
\mathbf{A}\mathbf{X}&=\mathbf{B} &&(\texttt{N}),\\
\mathbf{A}^{\mathsf{T}}\mathbf{X}&=\mathbf{B} &&(\texttt{T},\texttt{C}).
\end{aligned}$$

The hypothesis is the output certificate for the successful composition. It includes the returned factors and pivots, zero factorization status, and the actual RHS overwrite.
:::
