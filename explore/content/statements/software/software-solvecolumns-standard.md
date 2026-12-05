---
kind: statement
id: software-solvecolumns-standard
uid: 285d184c-d997-5dc7-b25e-b1f572fc42ea
---

::: theorem decl:NLAlib.Blas.Trsm.solveColumns_standard name="Componentwise triangular-solve residual"
Let $\mathbf{T}$ be the effective real triangular matrix of order $n$, selected from a unit lower or non-unit upper factor, directly or transposed. There are $r$ right-hand sides. The two column-major views have their own base addresses and leading dimensions at least $n$. The scalar codec must read back represented rational values. Every active RHS word encodes its input entry. If $r>0$, the stored coefficient triangle must also encode its entries. No coefficient read overlaps an active RHS write.

Suppose $0\le u<1$ and the executed scalar products, subtractions and non-unit divisions obey the relative error bound $|\mathrm{fl}(t)-t|\le u|t|$ for the exact result $t$ of each operation. If $r>0$, every used non-unit diagonal entry must be nonzero. The physical kernel terminates and returns the original memory with the active right-hand sides overwritten by $\mathbf{X}$. With $\eta_n=(1-u)^{-n}-1$, each right-hand side $\mathbf{b}_j$ and its computed column $\mathbf{x}_j$ ($0\le j<r$) satisfy

$$|\mathbf{b}_j-\mathbf{T}\mathbf{x}_j|\le\eta_n|\mathbf{T}|\,|\mathbf{x}_j|.$$

Absolute values and inequalities are entrywise. The product on the right is ordinary matrix–vector multiplication.
:::
