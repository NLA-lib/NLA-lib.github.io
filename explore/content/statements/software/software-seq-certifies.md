---
kind: statement
id: software-seq-certifies
uid: e9e05d2b-81ee-52f4-9377-2c745cfb1e17
---

::: theorem decl:NLAlib.Ops.Blas.seq_certifies name="Rounded sequential BLAS contracts"
Fix a scalar machine satisfying the standard model with $u\ge 0$ and any predicate of admitted lengths. Linking the sequential profile into any interpretation implementing its scalar instructions preserves those instructions and supplies total BLAS operation contracts. For every admitted $n\ge1$, the decoded dot product has the bound

$$\left|d-\sum_{i=0}^{n-1}x_i y_i\right|\le\bigl((1+u)^n-1\bigr)\sum_{i=0}^{n-1}|x_i y_i|.$$

At $n=0$ the decoded dot product is zero. For AXPY the coefficient is $(1+u)^2-1$, multiplying $|y_i|+|\alpha x_i|$ at every index. DOT writes to a separate output buffer. AXPY updates its last input in place. The contracts require initialized inputs and room for the outputs.
:::
