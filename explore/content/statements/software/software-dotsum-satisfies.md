---
kind: statement
id: software-dotsum-satisfies
uid: 7d7d3126-02c6-5368-bead-2797d6b02712
---

::: theorem decl:NLAlib.Ops.dotSum_satisfies name="Dot product as a callable operation"
Suppose the scalar interpretation realizes a standard-model machine with parameter $u$, and summation satisfies its contract with nonnegative coefficients $e_n$. For any admitted $n$, supply two initialized contiguous inputs and an output cell with room in a buffer distinct from the input buffers. The linked routine satisfies the total dot-product operation contract. It writes a decoded value $d$ with

$$\left|d-\sum_{i=0}^{n-1}x_i y_i\right|\le\bigl((1+u)(1+e_n)-1\bigr)\sum_{i=0}^{n-1}|x_i y_i|,$$

where $x_i,y_i$ are the decoded input words. A caller can apply this operation contract wherever its output-buffer and length conditions hold.
:::
