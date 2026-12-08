---
kind: statement
id: spectral-subdivision-scheduled-work
uid: 53021900-9b49-5e0f-a5c0-d3494ee8c70a
---

::: theorem result:spectral-subdivision-scheduled-work name="Work for the original subdivision schedule" id=theorem-spectral-subdivision-scheduled-work
Let $B=1+\lceil\log_2 n\rceil+\lceil\log_2(1/\delta)\rceil+\lceil\log_2(1/p)\rceil$ for an order $n\ge1$ and rational requests $0<\delta,p<1/2$. Assume each dense kernel costs at most $\kappa(1+k^3)$ at largest dimension $k$, with $\kappa\ge1$. With the caps selected by `schedule?`, every returned subdivision run, including fallback, costs at most $6{,}906{,}603{,}958\,\kappa n^3B^2$. The selector satisfies $L\le1480B$ and $c\le3344B$.
:::
