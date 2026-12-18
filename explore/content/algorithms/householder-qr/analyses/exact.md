---
uid: e0a387b4-a162-4af1-ac64-d7a23adec2f8
kind: analysis
id: exact
algorithm: householder-qr
title: Householder reconstruction and triangularity
summary: The accumulated reflector product gives a full unitary matrix.
status: ready
order: 0
theory:
- subspaces
- matrix-factorization-theory
library_results: false
---

The accumulated reflector product gives a full unitary matrix. Restricting to the required columns gives the thin factorization.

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

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
