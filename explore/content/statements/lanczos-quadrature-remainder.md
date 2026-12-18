---
kind: statement
id: lanczos-quadrature-remainder
uid: 55ec36e2-1a1b-4b0f-8625-bab7a04025a7
---

::: theorem decl:Matrix.IsHermitian.exists_re_quadForm_cfc_sub_re_star_dotProduct_lanczosFA_eq name="Lanczos quadrature remainder"
Let $\mathbf{A}$ be Hermitian with spectrum in $[a,a']$, $a<a'$. Suppose $q>0$ and $f$ is continuous on this interval and $2q$ times continuously differentiable in its interior. Let $\mathbf{u}_q$ be the exact Lanczos approximation to $f(\mathbf{A})\mathbf{b}$. For some $\xi\in(a,a')$,

$$\operatorname{Re}\bigl(\mathbf{b}^{\mathsf{H}} f(\mathbf{A})\mathbf{b} - \mathbf{b}^{\mathsf{H}}\mathbf{u}_q\bigr)
=\frac{f^{(2q)}(\xi)}{(2q)!}\,\|\pi_q(\mathbf{A})\mathbf{b}\|_2^2,$$

where $\pi_q$ is the monic orthogonal polynomial for the spectral measure induced by $\mathbf{A}$ and $\mathbf{b}$. A nonnegative derivative of order $2q$ therefore gives a lower estimate for the quadratic form.
:::
