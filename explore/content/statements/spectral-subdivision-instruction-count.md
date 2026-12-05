---
kind: statement
id: spectral-subdivision-instruction-count
uid: 888895db-e487-5c7b-ae2c-34877d44a2e5
---

::: theorem result:spectral-subdivision-instruction-count name="Instruction bound for the native program" id=theorem-spectral-subdivision-instruction-count
For order $n\ge 1$, rational tolerance $0<\delta<1/2$ and failure request $0<p<1/2$, let $L=L(n,\delta,p)$ and $c=c(n,\delta,p)$ be the depth and Newton iteration caps returned by NLAlib’s schedule selector. Let $W_{\rm Ops}(n,\delta,p)$ be the worst-case instruction count over returned subdivision runs with these caps, including fallbacks. Then
$$W_{\rm Ops}(n,\delta,p)\le Lc(115n^4+814n^3+1323n^2+741n)+L(279n^3+686n^2+929n+174)+166n^2+29n+243.$$
Scalar operations, samples, queries, control instructions and dense kernel calls each have weight one. The Lean theorem holds for arbitrary caps. Substituting the selected caps gives the bound above.
:::
