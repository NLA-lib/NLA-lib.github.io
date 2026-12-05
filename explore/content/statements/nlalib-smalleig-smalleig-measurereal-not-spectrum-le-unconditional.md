---
kind: statement
id: nlalib-smalleig-smalleig-measurereal-not-spectrum-le-unconditional
uid: 4db025d7-bfbb-5ade-a7bc-94a4f0d7e94f
---

::: theorem decl:NLAlib.SmallEig.smallEig_measureReal_not_spectrum_le_unconditional name="Theorem 1.1: eigenvalues, backward error" id=accuracy
Assume the [arithmetic and sampling assumptions](/explore/algorithms/inverse-iteration/implementations/small-eig/#section-model-of-arithmetic), with $u\le u_{\mathrm{SmallEig}}$ at the proved tail records. Let $n+1\le n_{\max}$, let $\mathbf{M}$ be a complex matrix of order $n+1$ with $\|\mathbf{M}\|_2\le\Sigma$, and let $0<\delta\le\Sigma$ and $0<\varphi\le1$. Start `smallEigProg` from a memory holding $\mathbf{M}$ and the parameter words. Draw a random tape with the prescribed stream laws.

With probability at least $1-\varphi$, the run succeeds, writes only the matrix and the accumulator, and stores an upper triangular $\widehat{\mathbf{T}}_b$. Its diagonal lists the eigenvalues of $\mathbf{M}+\mathbf{E}$ for some $\|\mathbf{E}\|_2\le\delta$.
:::
