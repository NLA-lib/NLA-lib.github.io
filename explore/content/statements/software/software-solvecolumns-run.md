---
kind: statement
id: software-solvecolumns-run
uid: fe465947-a79a-5acc-bba2-02e32960fb52
---

::: theorem decl:NLAlib.Blas.Trsm.solveColumns_run name="Complete memory after triangular substitution"
Let $\mathbf{T}$ be the effective real triangular matrix of order $n$, selected from a unit lower or non-unit upper factor, directly or transposed. There are $r$ right-hand sides. The two column-major views have their own base addresses and leading dimensions at least $n$. The scalar codec must read back represented rational values. Every active RHS word encodes its input entry. If $r>0$, the stored coefficient triangle must also encode its entries. No coefficient read overlaps an active RHS write.

For any rational-word scalar machine $M$, let $\mathbf{X}_M$ be the columns obtained by substitution using its multiplication, subtraction and optional division, in the traversal order for the selected triangle. Then

$$\mu_{\rm out}=\operatorname{writeRhs}(\mu_{\rm in},\mathbf{X}_M).$$

The kernel terminates, updates the encoded right-hand sides, and preserves the remaining memory, including padding and the tape position. This execution result requires no numerical accuracy or nonzero-pivot assumption on the machine’s total arithmetic.
:::
