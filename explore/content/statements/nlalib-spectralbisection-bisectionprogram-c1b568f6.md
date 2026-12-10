---
kind: statement
id: nlalib-spectralbisection-bisectionprogram-c1b568f6
uid: c1b568f6-4bc5-5e42-91e7-8b77a20c9e57
---

::: definition decl:NLAlib.SpectralBisection.bisectionProgram name="Stored spectral bisection" id=algorithm
Supply a radius bound $R_0$, tolerance $\varepsilon$, precision parameter $\beta$, depth budget $L$, sign-iteration cap $c$, and a random tape. Store complex entries as adjacent real and imaginary words.

**Initialize.** Store the matrix and parameters at the root. At each downward level, draw $n$ uniform words and $4n^2$ Gaussian words. Read the matrix, radius $R$, tolerance and depth counter $\ell$ for each active node.

**Handle terminal nodes.** For a singleton, store the identity basis and its real diagonal value. For a sufficiently small spectral window, store the identity basis and zero values.

**Split an active node.** Shift the matrix by a sample of scale $R/\ell$. Apply capped [Newton–Schulz sign iteration](/explore/statements/33cd8a3d-4740-5cbd-82aa-7e67e7c152da/) to get $\mathbf{B}$ and form
$$\mathbf{P}_+=(\mathbf{B}+\mathbf{I})/2,\qquad \mathbf{P}_-=-(\mathbf{B}-\mathbf{I})/2.$$

Round the computed trace of $\mathbf{P}_+$ and clamp it to the node dimension to estimate the positive rank. For zero or full rank, store the corresponding shifted child. Otherwise project Gaussian samples, use [QR](/explore/statements/adb72f11-3503-58f9-89c4-98a60c4f7a40/) to obtain bases $\mathbf{Q}_+$ and $\mathbf{Q}_-$, and compress the matrix onto them to form the two shifted children.

**Reconstruct.** At the depth boundary, store identity bases and zero values. Traverse upward, combining child bases and restoring shifts. Copy the root basis and values to the output buffers and release scratch storage.

All instructions, including computation of one-half and the trace, use the supplied word arithmetic. Reaching either cap produces a defined output. The [precision theorem](/explore/algorithms/hermitian-spectral-bisection/implementations/shah-eigh/#precision) gives sufficient conditions for numerical accuracy.
:::
