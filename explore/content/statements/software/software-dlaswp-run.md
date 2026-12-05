---
kind: statement
id: software-dlaswp-run
uid: 43f3adc6-55ae-5fd9-93dd-0259ec5d3854
---

::: theorem decl:NLAlib.Fortran.RowSwaps.dlaswp_run name="Row permutation on the caller’s matrix"
Let an initialized $m$-by-$n$ column-major matrix $\mathbf{A}$ occupy the indicated caller view. Choose a valid nonempty pivot-row interval and a signed pivot increment, with the strided pivot addresses, loop counters and leading dimension valid in the integer model. Supply the one-based pivot words at the addressed positions. Let $\pi(i)$ be the original row ending at position $i$ after applying the indicated exchanges in ascending row order for a positive increment and descending order for a negative increment. The generated DLASWP terminates with

$$a'_{ij}=a_{\pi(i),j}\qquad(1\le i\le m,\;1\le j\le n).$$

Every active column undergoes the same exchanges. Padding, pivot words, caller scalars and tape position are preserved. Increments can have magnitude greater than one. With zero increment the permutation is the identity.
:::
