---
kind: statement
id: software-solvecolumns-exact
uid: c4c75193-f776-5fb1-8cb6-e874af831dc4
---

::: theorem decl:NLAlib.Blas.Trsm.solveColumns_exact name="Exact solution in the returned right-hand sides"
Let $\mathbf{T}$ be the effective real triangular matrix of order $n$, selected from a unit lower or non-unit upper factor, directly or transposed. There are $r$ right-hand sides. The two column-major views have their own base addresses and leading dimensions at least $n$. The scalar codec must read back represented rational values. Every active RHS word encodes its input entry. If $r>0$, the stored coefficient triangle must also encode its entries. No coefficient read overlaps an active RHS write.

Assume multiplication, subtraction and division on the rational scalar machine return their exact values for all operands. If $r>0$, require every used non-unit diagonal entry to be nonzero. The kernel terminates, replaces exactly the active right-hand sides by the encoded matrix $\mathbf{X}$, and satisfies

$$\mathbf{T}\mathbf{X}=\mathbf{B}.$$

With no right-hand sides the pivot condition is empty. The unit diagonal is implicit and need not be stored.
:::
