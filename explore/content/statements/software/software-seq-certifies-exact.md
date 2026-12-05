---
kind: statement
id: software-seq-certifies-exact
uid: 65ca7a48-c125-5170-857b-417e1d1c5a78
---

::: theorem decl:NLAlib.Ops.Blas.seq_certifies_exact name="Exact decoded dot product and AXPY"
Let $M$ be any scalar machine with an exact real decoding, and fix any predicate of admitted lengths. Linking the sequential BLAS profile into any interpretation implementing $M$ preserves its scalar operations and supplies total exact BLAS contracts. For every admitted $n$, the dot-product and AXPY operations give

$$d=\sum_{i=0}^{n-1}x_i y_i,\qquad z_i=y_i+\alpha x_i\quad(0\le i<n).$$

All symbols in these equalities are decoded real values. The dot product writes to a buffer distinct from the input buffers. AXPY updates its last input in place with the other inputs in separate buffers from that output. Both contracts apply to live operands with initialized inputs and sufficient output space.
:::
