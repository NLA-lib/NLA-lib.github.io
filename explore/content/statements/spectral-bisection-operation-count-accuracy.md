---
kind: statement
id: spectral-bisection-operation-count-accuracy
uid: c6b82b37-af7d-54c6-8a6e-3649062c1667
---

::: theorem result:spectral-bisection-operation-count-accuracy name="Hermitian bisection with a supplied norm bound" id=operation-count-accuracy
Let $\mathbf{A}\in\mathbb C^{n\times n}$ be stored Hermitian, $n\ge2$, and let $R>0$ satisfy $\|\mathbf{A}\|_2\le R$. Fix $0<\delta\le2^{-15}$ and $0<p\le1$. Choose depth $L\ge\lceil\log_2(1/\delta)\rceil+5$, a positive sign tolerance $\beta$, and an iteration cap $c$ satisfying Shah’s bounds. Assume the dense floating-point model meets the precision, range, kernel and sampling conditions at $(n,R,\delta,p)$. [Parameter definitions and machine hypotheses](/explore/algorithms/hermitian-spectral-bisection/implementations/shah-eigh/#counted-diagonalization-accuracy)

With probability at least $1-p$, spectral bisection returns $\mathbf{Q}\in\mathbb C^{n\times n}$ and $\mathbf{d}\in\mathbb R^n$ satisfying

$$\|\mathbf{A}-\mathbf{Q}\operatorname{diag}(\mathbf{d})\mathbf{Q}^{\mathsf H}\|_2\le2\delta R,\qquad 1-\delta/3\le\sigma_i(\mathbf{Q})\le1+\delta/3\quad(1\le i\le n).$$

If $T$ is monotone and superadditive and each multiplication or QR of largest dimension $k$ costs at most $T(k)$, then on every tape the work and sequential span are each at most

$$(L+1)cP(n)+LQ(n)+S(n)+(L+1)(2c+11)T(n),$$

where $P(n)=362n^3+146n^2+222n$, $Q(n)=1587n^3+760n^2+2429n+305$, and $S(n)=1599n^3+818n^2+2509n+680$. The polynomial terms count unit-cost scalar and structural instructions. [Per-kernel work and peak live storage](/explore/algorithms/hermitian-spectral-bisection/implementations/shah-eigh/#counted-diagonalization-cost)
:::
