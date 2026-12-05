---
kind: statement
id: software-gemm-run-roundoff
uid: 35a67c5b-5c0b-56f9-bd53-5b422d3399ea
---

::: theorem decl:NLAlib.Blas.Gemm.run_roundoff name="Componentwise error of the stored Schur update"
Let $\mathbf A\in\mathbb R^{m\times k}$, $\mathbf B\in\mathbb R^{k\times n}$ and $\mathbf C\in\mathbb R^{m\times n}$ be the decoded input views for $\mathbf C\leftarrow\mathbf C-\mathbf A\mathbf B$. Each column-major view has its own base and leading dimension. The views may overlap. The destination must be readable. When $m,k,n>0$, all three buffers must be live, both factor views readable, and the destination leading dimension at least $m$.

Let $u\ge0$. Assume the evaluator implements the scalar machine and, for each nonempty dot product, its starting zero is exact. Every executed scalar multiplication, accumulation addition and final subtraction has absolute error at most $u$ times the absolute value of its exact result on those operands. Let $\mathbf H=|\mathbf A|\,|\mathbf B|$, where $|\cdot|$ acts entrywise and juxtaposition denotes ordinary matrix multiplication. Define

$$\eta_k=(1+u)^{2k+1}-1.$$

The call succeeds. For every destination entry $(i,j)$, let $e_{ij}$ be the stored, decoded output minus $(\mathbf C-\mathbf A\mathbf B)_{ij}$. Then

$$|e_{ij}|\le u|C_{ij}|+\eta_k H_{ij}.$$

All words outside the active destination and the tape position are preserved. A zero row, column or inner dimension returns the original memory without any factor-read or arithmetic-range assumption.
:::
