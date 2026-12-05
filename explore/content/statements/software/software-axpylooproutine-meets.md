---
kind: statement
id: software-axpylooproutine-meets
uid: 3317c6d3-33a9-51b7-b214-694372af3d00
---

::: theorem decl:NLAlib.Ops.axpyLoopRoutine_meets name="Componentwise error of the AXPY loop"
Let $\alpha,x_i,y_i$ be the decoded values of the scalar, the input vector and the original output vector. Suppose the scalar interpretation implements a standard-model machine with $u\ge 0$. For every admitted length $n$, the routine terminates on live, initialized and appropriately separated operands with room for the in-place update. Its output entries $z_i$ satisfy

$$|z_i-(y_i+\alpha x_i)|\le\bigl((1+u)^2-1\bigr)(|y_i|+|\alpha x_i|),\qquad 0\le i<n.$$

Only the output block changes in the caller’s storage.
:::
