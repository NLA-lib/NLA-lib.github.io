---
kind: statement
id: software-dtrtrs-singular
uid: 1f976282-c8c7-57a8-aec9-c4a8b86a7395
---

::: theorem decl:NLAlib.Fortran.dtrtrs_singular name="First zero on a non-unit triangular diagonal"
Let the order $n$ fit the signed integer model, let both leading dimensions be at least $n$, and choose `UPLO` in `U,L`, `TRANS` in `N,T,C`, and `DIAG = N`, allowing either case. Suppose $1\le k\le n$, and the diagonal words through $k$ are represented rational values with

$$a_{ii}\ne0\quad(1\le i<k),\qquad a_{kk}=0.$$

For every initial `INFO` word, tape, tape position and external binding, generated DTRTRS returns the original memory with exactly `INFO` set to $k$. The RHS need not contain any initialized values and its column count may be zero. The singular return precedes the call to DTRSM.
:::
