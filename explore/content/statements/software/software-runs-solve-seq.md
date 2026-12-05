---
kind: statement
id: software-runs-solve-seq
uid: 87057a72-145f-52a8-9fa6-03ad59373753
---

::: theorem decl:NLAlib.Krylov.CG.HSCG.Carried.Rounded.runs_solve_seq name="Ordinary CG calls the rounded sequential BLAS profile"
Let $\mathbf{A}$ be real symmetric of order $n$ with spectrum in $[a,a']$, $a>0$. Start from a decoded zero initial guess, use an iteration cap $c$, a standard scalar machine with $u\ge0$, and an exact comparison interpretation. The matrix–vector operation must return $\mathbf{w}$ satisfying $\|\mathbf{w}-\mathbf{A}\mathbf{v}\|_2\le e_m\|\mathbf{A}\|_2\|\mathbf{v}\|_2$. Suppose $e$ dominates $e_m,u$ and the sequential DOT and AXPY coefficients for this call, and

$$e\le 1/100,\qquad 3ea'\le a,\qquad c^2\sqrt{c}\,e\,(a'/a)^2\le 10^{-5}.$$

Provide five distinct live buffers for the initialized right-hand side, initialized guess, residual, search direction and scalar cache, with room for all updates. CG with linked sequential BLAS then terminates within its declared operation-count budget and peak-scratch bound $2n+4$, preserving its tape position. The output is either the zero-step state (when $c=0$ or the right-hand side is zero), or the stored iterate, updated residual, search direction and cache of a computed run of $m\le c$ steps. In the zero-step state the iterate is zero and the residual and direction both equal the right-hand side. In the run case the following conclusions hold. An early stop ($m<c$) has $\mathbf{r}_m=\mathbf{0}$. The true and updated residuals obey

$$\|\mathbf{b}-\mathbf{A}\mathbf{x}_m-\mathbf{r}_m\|_2\le e\sum_{j=0}^{m-1}\left[\|\mathbf{A}\|_2\bigl(\|\mathbf{x}_j\|_2+4\gamma_j\|\mathbf{p}_j\|_2\bigr)+\|\mathbf{r}_j\|_2\right],$$

where $\gamma_j$ is the computed step length. The matrix–vector operation retains its own error contract when the profile supplies the BLAS calls.
:::
