---
kind: statement
id: software-gemm-run-exact
uid: 7be73cd4-55d9-53df-af68-7482c3b2b9be
---

::: theorem decl:NLAlib.Blas.Gemm.run_exact name="Exact Schur update in the returned destination"
Let $\mathbf A$, $\mathbf B$ and $\mathbf C$ be the entry values of column-major views of sizes $m\times k$, $k\times n$ and $m\times n$, decoded to real numbers. The two factors are untransposed. The product coefficient is $-1$ and the destination coefficient is $1$. The destination must be readable. For $m,k,n>0$, require all three views to refer to live buffers, both factors to be readable, and the destination leading dimension to be at least $m$. The views may overlap.

Suppose the evaluator implements the scalar machine. For a nonempty update, suppose its literal zero decodes to zero and the multiplications, additions and final subtractions actually used are exact after decoding. Then the call succeeds and its returned destination decodes to

$$\widehat{\mathbf C}=\mathbf C-\mathbf A\mathbf B.$$

Every word outside the active destination is preserved, including padding, and the tape position is unchanged. When any dimension is zero the call returns its original memory, without reading a factor or performing arithmetic.
:::
