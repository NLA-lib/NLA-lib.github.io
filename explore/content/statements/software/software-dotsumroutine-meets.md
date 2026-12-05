---
kind: statement
id: software-dotsumroutine-meets
uid: b43efc17-750d-5fb8-988c-e2c4f3ed70c1
---

::: theorem decl:NLAlib.Ops.dotSumRoutine_meets name="Error of products followed by summation"
Let $x_i,y_i$ denote the decoded real entries of two initialized contiguous blocks of an admitted length $n$. Suppose the scalar instructions implement a machine with standard-model parameter $u$, and its summation operation, on every admitted length $n$, returns a decoded sum with absolute error at most $e_n$ times the sum of the absolute summands, where $e_n\ge 0$. Given live operands, an available output cell and the routine’s separation conditions, the product-and-sum routine terminates and writes a word with decoded value $d$ satisfying

$$\left|d-\sum_{i=0}^{n-1}x_i y_i\right|\le\bigl((1+u)(1+e_n)-1\bigr)\sum_{i=0}^{n-1}|x_i y_i|.$$

The routine reads the inputs at their supplied offsets and frames the caller’s storage outside its scalar output.
:::
