---
kind: algorithm
id: householder-qr
title: Householder QR factorization
summary: Clear successive column tails with unitary reflectors; exact full and thin QR theorems.
status: ready
theory: [subspaces, matrix-factorization-theory]
families: [matrix-factorizations]
library_results: false
search_aliases: [Householder reflections, Householder reflectors, full QR, thin QR]
---

Householder QR factors any real or complex $m\times n$ matrix, including rank-deficient and wide matrices. The library defines the complete mathematical recurrence and proves full QR. For $n\le m$, taking the first $n$ columns of the unitary factor gives thin QR. See [QR factorization](/explore/algorithms/qr/) for the factorization itself and [Gram–Schmidt](/explore/algorithms/gram-schmidt/) for projection-based programs.

## Algorithm

Start with $Q=I_m$ and $W=A$. For $k=0,\ldots,n-1$, use the identity if $k\ge m$. Otherwise, let $x$ be column $k$ of $W$ with entries before $k$ replaced by zero. Set
$$\omega=\begin{cases}1&x_k=0,\\x_k/|x_k|&x_k\ne0,\end{cases}\qquad
v=x+\omega\|x\|_2 e_k,\qquad H_k=I-\frac{2vv^{\mathsf H}}{\|v\|_2^2}.$$
For $v=0$, the reflector is the identity. Update $Q\leftarrow QH_k$ and $W\leftarrow H_kW$. Return $Q$ and $R=W$. The phase choice avoids subtracting quantities of nearly equal magnitude in forming $v$; this mathematical construction alone is not a rounded-execution stability theorem.

::: definition decl:NLAlib.householder name="Reflector matrix"
The exact reflector matrix, including the identity convention for the zero vector.
:::

::: definition decl:NLAlib.householderVector name="Reflector vector"
The phase convention used by the recurrence, including the zero-coordinate branch.
:::

::: definition decl:NLAlib.householderTailReflector name="Tail reflector"
The reflector fixes coordinates before the current column and clears the rest of its tail.
:::

::: definition decl:NLAlib.householderStep name="One column-clearing step"
The step selects a column tail within the matrix bounds and otherwise uses the identity.
:::

::: definition decl:NLAlib.householderState name="Actual mathematical recurrence"
The source definition accumulates the unitary factor and transformed matrix. Its Lean definition is noncomputable; it is not a stored scalar Ops routine.
:::

## Exact guarantees

::: theorem decl:NLAlib.householderQ_mul_householderR name="Reconstruction"
For every real or complex $m\times n$ matrix, the resulting full factors satisfy $QR=A$, with $Q$ of shape $m\times m$ and $R$ of shape $m\times n$. No rank assumption is needed.
:::

::: theorem decl:NLAlib.hasOrthonormalCols_householderQ name="Unitary full factor"
The full factor satisfies $Q^{\mathsf H}Q=I_m$.
:::

::: theorem decl:NLAlib.isUpperTrapezoidal_householderR name="Triangular structure"
The transformed matrix satisfies $R_{ij}=0$ whenever $j<i$.
:::

::: theorem decl:NLAlib.isQR_householder name="Thin QR"
If $n\le m$, the first $n$ columns of $Q$ and first $n$ rows of $R$ give a thin QR factorization of $A$. Rank deficiency is allowed; triangular diagonal entries may be zero.
:::

## Implementation coverage

The definitions above expose the actual mathematical construction and its exact proofs. This page does not present a stored Householder QR driver, a compact reflector representation, blocked updates, an Ops instruction or scratch bound, or a rounded backward-error certificate for such a driver. Those require separate routines and execution theorems.

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}

## Family

{{ generated:families }}
