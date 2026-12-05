---
kind: statement
id: software-dgetf2-backward-error
uid: 375d6771-84cd-5c50-95e5-1379995e282b
---

::: theorem decl:NLAlib.Fortran.Lu.RoundedRun.dgetf2_backward_error name="Componentwise backward error of the returned LU factors"
Let the initialized column-major input represent $\mathbf{A}\in\mathbb{Q}^{m\times n}$, let $s=\min(m,n)$, and assume the matrix and pivot views fit the buffers, with valid leading dimension and signed loop bounds. Let $u\ge0$. The pivot query must return the first active absolute maximum, the safe-minimum query must return the specified positive value, and the exchange, scaling and rank-one update must satisfy their contracts. Require the rounding bounds on the operands actually reached.

The whole generated DGETF2 routine terminates. Let $\mathbf{Q}$ apply its recorded row exchanges in order and let $\mathbf{L}\in\mathbb{Q}^{m\times s}$ and $\mathbf{U}\in\mathbb{Q}^{s\times n}$ be decoded from its returned packed array. Then

$$\begin{aligned}
|\mathbf{Q}\mathbf{A}-\mathbf{L}\mathbf{U}|&\le\mathbf{E}_s,\\
\mathbf{E}_0&=\mathbf{0},\\
\mathbf{E}_{k+1}&=\mathbf{S}_k\mathbf{E}_k+\mathbf{D}_k.
\end{aligned}$$

Here $\mathbf{S}_k$ is the actual pivot exchange. The local allowance $\mathbf{D}_k$ uses the post-swap array. Below the pivot in the eliminated column, its coefficient on the entry magnitude is $2u+u^2$ for reciprocal scaling or $u$ for direct division. In the trailing block it is $u|a_{ij}|+(2u+u^2)|\ell_{ik}a_{kj}|$, using the computed multiplier. Other entries have zero allowance. Inequalities and absolute values are entrywise.

If $G\ge0$ bounds the magnitudes of all active entries at the start of every stage, every residual entry is at most $s\,[u+(2u+u^2)(1+2u+u^2)]G$. The routine records one-based pivots, preserves padding, and sets `INFO` to the first computed zero pivot or to zero if there is none. The theorem includes empty, rectangular and singular inputs.
:::
