---
kind: statement
id: software-trsm-standard-contract
uid: 38aa8dd8-9bcd-51db-bfff-3b03c3e58739
---

::: theorem decl:NLAlib.Fortran.Lu.Solve.trsm_standard_contract name="Memory and accuracy of the triangular solves in xGETRS"
Suppose the physical packed coefficient view encodes $\mathbf{P}\in\mathbb{Q}^{n\times n}$ at all its active column-major addresses. For any rational scalar machine and $0\le u<1$, the NLAlib substitution binding realizes DGETRS’s physical DTRSM call for every right-hand side and each of its four triangular modes. It also supplies the following numerical contract. If the packed diagonal is nonzero and the executed arithmetic is in range for a given call with effective factor $\mathbf{T}$, its returned $\mathbf{X}$ satisfies

$$|\mathbf{B}-\mathbf{T}\mathbf{X}|\le\bigl((1-u)^{-n}-1\bigr)|\mathbf{T}|\,|\mathbf{X}|.$$

The products are ordinary matrix products and the inequalities are entrywise. Physical execution and numerical accuracy refer to the same scalar substitution implementation.
:::
