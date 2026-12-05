---
kind: statement
id: software-dotsum-wp-seq
uid: 37603743-cb99-5c12-9ebd-5615f9028591
---

::: theorem decl:NLAlib.Ops.dotSum_wp_seq name="The word returned by sequential summation"
Let $x_i,y_i$ be the input **words** in two readable contiguous blocks of equal length $n$. On any scalar machine $M$, for any tape, live input and output buffers, and an output address with room for a word, the total execution with sequential summation returns the original memory with precisely its output cell updated. For $n=0$ the word is the machine literal zero. For $n>0$ it is $s_{n-1}$, where

$$p_i=M_{\mathrm{mul}}(x_i,y_i),\qquad s_0=p_0,\qquad s_{i+1}=M_{\mathrm{add}}(s_i,p_{i+1}).$$

This execution equality allows the output to alias an input. The product loop has already copied the products into private scratch storage before the output is written.
:::
