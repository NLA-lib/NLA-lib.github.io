---
kind: statement
id: software-axpyloop-satisfies
uid: 9d4d4dc1-dc26-5afb-a2d1-b46ae632d0dc
---

::: theorem decl:NLAlib.Ops.axpyLoop_satisfies name="AXPY as a callable in-place operation"
Suppose the scalar interpretation realizes a machine satisfying the standard model with $u\ge 0$. For any admitted length $n$, the operation takes an initialized scalar and two initialized contiguous vectors. Its output must be the last input block, with the scalar and first vector in other buffers. The implementation satisfies the total in-place contract. For each index of the overwritten vector,

$$|z_i-(y_i+\alpha x_i)|\le\bigl((1+u)^2-1\bigr)(|y_i|+|\alpha x_i|),\qquad 0\le i<n,$$

with all values decoded to real numbers and $y_i$ taken before the call.
:::
