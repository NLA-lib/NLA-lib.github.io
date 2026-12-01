---
kind: algorithm
id: givens-hessenberg-qr
title: Givens QR of an upper Hessenberg matrix
summary: Clear one subdiagonal entry per column of a tall upper Hessenberg matrix.
status: ready
theory: [subspaces, matrix-factorization-theory]
families: [matrix-factorizations]
library_results: false
result_ids: [givens-qr]
search_aliases: [Givens rotations, plane rotations, Hessenberg QR]
---

This recurrence gives [thin QR](/explore/algorithms/qr/) for an $m\times p$ **upper Hessenberg** matrix with $p\le m$. One adjacent-row rotation per column suffices because entries below the first subdiagonal are already zero. It is not a general dense Givens QR driver. The progressive form supports GMRES and MINRES least-squares problems; [shifted QR](/explore/algorithms/qr-iteration/) is a separate eigenvalue algorithm.

## Implementations

{{ generated:implementations }}

The listed row-rotation program is an actual stored component. It does not by itself implement the complete factorization recurrence below.

## Algorithm

Start with $Q=I_m$ and $W=H$. For $k=0,\ldots,p-1$, use the identity when $k+1\ge m$. Otherwise set $u=W_{kk}$, $v=W_{k+1,k}$, and $r=\sqrt{|u|^2+|v|^2}$. If $r=0$, choose $(c,s)=(1,0)$; otherwise choose $(c,s)=(\overline u/r,\overline v/r)$. Embed
$$G_k=\begin{bmatrix}c&s\\-\overline s&\overline c\end{bmatrix}$$
in coordinates $k,k+1$, with the identity elsewhere. Update $Q\leftarrow QG_k^{\mathsf H}$ and $W\leftarrow G_kW$. Return the first $p$ columns of $Q$ and first $p$ rows of $W$.

::: definition decl:NLAlib.givensCoeffs name="Rotation coefficients"
The coefficients include the zero-pair branch and clear the second coordinate in exact arithmetic.
:::

::: definition decl:NLAlib.givensHessenbergStep name="One adjacent-plane step"
The rotation acts on coordinates $k,k+1$ when both the row pair and current column exist, and is the identity otherwise.
:::

::: definition decl:NLAlib.givensHessenbergState name="Actual mathematical recurrence"
The accumulated unitary factor and partially triangularized matrix after each step. This is a noncomputable mathematical definition, distinct from a stored factorization routine.
:::

## Exact guarantees

::: theorem decl:NLAlib.isQR_givensHessenberg name="Thin Hessenberg QR"
If $H$ is upper Hessenberg and $p\le m$, the leading factors form a thin QR factorization: $H=Q_{\mathrm{thin}}R_{\mathrm{thin}}$, $Q_{\mathrm{thin}}^{\mathsf H}Q_{\mathrm{thin}}=I_p$, and $R_{\mathrm{thin}}$ is upper triangular. Full column rank is not required.
:::

::: theorem decl:NLAlib.forall_givensHessenbergR_apply_self_ne_zero_iff name="When triangular solves are nonsingular"
For the same tall upper Hessenberg input, all triangular pivots are nonzero exactly when $H$ has full column rank. A nonsingular back substitution therefore needs this additional rank condition.
:::

::: theorem decl:NLAlib.givensHessenbergR_apply_eq_zero_of_add_two_lt name="Tridiagonal bandwidth"
If $H^{\mathsf H}$ is also upper Hessenberg, as for a rectangular tridiagonal input, then $R_{ij}=0$ for $j>i+2$: the triangularized matrix has only its diagonal and two superdiagonals.
:::

## Coverage limits

The recurrence and exact QR results are mathematical. The stored component below has its own input layout and machine specification. A general dense Givens QR program, a stored end-to-end correspondence theorem for this entire Hessenberg recurrence, and its combined work, scratch and rounded factorization guarantees are not presented here. Rounded rotation and shifted-QR results should not be read as a certificate for an absent dense factorization driver.

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}

## Family

{{ generated:families }}
