---
kind: statement
id: spectral-subdivision-instruction-count
uid: 888895db-e487-5c7b-ae2c-34877d44a2e5
---

::: theorem result:spectral-subdivision-instruction-count name="Instruction bound for the native program" id=theorem-spectral-subdivision-instruction-count
At order $n$, depth cap $L$ and Newton cap $c$, every returned execution, including a fallback, uses at most
$$Lc(115n^4+814n^3+1323n^2+741n)+L(279n^3+686n^2+929n+174)+166n^2+29n+243$$
unit instructions. The count includes scalar operations, samples, queries, control and each dense kernel call at unit weight. It conservatively charges each scanned block slot at the full matrix order.
:::
