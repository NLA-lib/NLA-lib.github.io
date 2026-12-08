---
kind: statement
id: spectral-subdivision-checked-output
uid: b189f19e-3e2e-5418-8b10-2736352685e7
---

::: theorem result:spectral-subdivision-checked-output name="Accuracy and work of a checked native run" id=theorem-spectral-subdivision-checked-output
Suppose `checkedRun` returns at tolerance $\delta$, using an exact rational decoder for the stored words. Its final memory has zero decoded status and stores an exactly upper triangular $\mathbf{T}$ and a basis $\mathbf{Q}$ satisfying
$$\|\mathbf{A}-\mathbf{Q}\mathbf{T}\mathbf{Q}^{\mathsf H}\|_2\le\delta,\qquad \|\mathbf{Q}^{\mathsf H}\mathbf{Q}-\mathbf{I}\|_2\le\delta.$$
The check uses the original stored input and both squared Frobenius norms. The same subdivision execution satisfies the native instruction cap. A zero completion flag by itself only records that the subdivision reached scalar blocks.
:::
