---
kind: statement
id: software-dgetrf2-panel-run-standard
uid: 1fa3c946-74a5-5d9c-becb-f69a71501eaf
---

::: theorem decl:NLAlib.Fortran.Dgetrf2Panel.run_standard name="Stored results of the two-call recursive LU panel update"
Consider the triangular solve and trailing update in the recursive branch of Reference LAPACK's DGETRF2. Start after the left panel has been factored and its pivots applied to the right. Let $p=\lfloor\min(m,n)/2\rfloor$. In one live column-major allocation with leading dimension at least $m$, the stored strict lower triangle of the leading $p\times p$ block represents a unit lower triangular matrix $\mathbf L$. Let $\mathbf R$, $\mathbf A$ and $\mathbf C$ be the stored upper-right, lower-left and trailing blocks at entry.

Suppose the evaluator implements the scalar machine over rational words, $0\le u<1$, and each multiplication, addition and subtraction used by the two calls meets its local relative error bound. The unit lower solve needs no division. In a nonempty Schur update each dot-product accumulator starts at an exactly decoded zero. The second call reads the **computed** horizontal panel $\mathbf X$ from the memory returned by the first call. Put

$$\begin{aligned}
\theta_p&=(1-u)^{-p}-1,\\
\eta_p&=(1+u)^{2p+1}-1.
\end{aligned}$$

The two calls succeed. The upper-right and trailing blocks of the final memory contain $\mathbf X$ and $\mathbf Z$, respectively. With absolute values and inequalities interpreted entrywise,

$$|\mathbf R-\mathbf L\mathbf X|\le\theta_p|\mathbf L|\,|\mathbf X|.$$

Writing $\mathbf E=\mathbf Z-(\mathbf C-\mathbf A\mathbf X)$, the trailing block also satisfies

$$|\mathbf E|\le u|\mathbf C|+\eta_p|\mathbf A|\,|\mathbf X|.$$

Every word outside these two output blocks is preserved, including the left panel and padding. The tape position is unchanged. The factorization of the trailing block follows this fragment in the source.
:::
