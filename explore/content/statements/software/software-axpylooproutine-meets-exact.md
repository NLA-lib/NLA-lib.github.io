---
kind: statement
id: software-axpylooproutine-meets-exact
uid: a65f9cde-2ab7-5840-b63a-4de9180ffa7b
---

::: theorem decl:NLAlib.Ops.axpyLoopRoutine_meets_exact name="The machine words stored by the AXPY loop"
For any scalar machine $M$ and interpretation implementing its instructions, call the routine on live, initialized operands with room for the in-place output and the routine’s separation conditions. For every length $n$ and index $0\le i<n$, the updated block contains the word

$$z_i=M_{\mathrm{add}}\bigl(y_i,M_{\mathrm{mul}}(\alpha,x_i)\bigr).$$

Here $\alpha,x_i,y_i$ are the original machine words. The routine terminates, releases its scratch cell, and preserves storage outside the output block. This equality also holds for machines whose operations round.
:::
