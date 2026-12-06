---
uid: 94d6677e-bd86-5a52-b7ad-7fd733ec7230
kind: implementation
id: sampled-qr
algorithm: deflation
title: Sampled QR subspace extraction
summary: Draw a full square Gaussian probe and extract the requested number of basis columns.
status: ready
sections_collapsed: true
library_algorithm: deflate
library_results: false
arithmetic_models:
- id: word
  title: Stored-word operations
- id: gaussian
  title: Accurate primitives and Gaussian samples
---

::: implementation-theorem
id: sampled-deflation
label: Main theorem
title: Gaussian subspace extraction
input: A stored complex square matrix $P$ of order $n$ and a requested dimension $0\le r\le n$.
output: |-
  A separate complex $n\times r$ output block. The input words are preserved and the tape position advances by exactly $2n^2$.
algorithm: |-
  Draw a complex $n\times n$ matrix $G$, form $Y=PG$, compute the full square QR of $Y$, and copy the first $r$ columns of its stored $Q$ factor.
algorithm_sources:
- decl:NLAlib.Deflation.program
- decl:NLAlib.Deflation.apply
cost: |-
  Static work, span and peak space charge the supplied matrix primitive work and workspace functions.
operations:
- name: Scalar sample reads
  count: $2n^2$
  guarantee: Two real samples per complex entry.
- name: Square matrix primitives
  count: 1 multiply, 1 QR
  guarantee: Both operate at order $n$, including when $r<n$.
- name: Output copy
  count: $nr$ complex entries
  guarantee: Copy the requested columns.
storage:
- name: Input and output
  count: $2n^2+2nr$ real words
  details: Column-major complex entries occupy two words.
- name: Scoped matrices
  count: $8n^2$ real words
  details: |-
    The program allocates four square buffers for $G,Y,Q,R$. The static peak also accounts for nested workspace.
models:
  word:
    assumptions: |-
      Supply valid buffers at admitted sizes, $r\le n$ and the functional contracts for matrix multiplication and QR.
    accuracy: |-
      On every tape, the program terminates within its resource bounds and stores exactly the leading columns returned by the chosen QR on the sampled product.
    sources:
    - decl:NLAlib.Deflation.deflateAlgorithm
    - decl:NLAlib.Deflation.wordSpecification
  gaussian:
    assumptions: |-
      The decoded input is within $\beta\le1$ in spectral norm of $USV^{\mathsf H}$, where $U,V$ have orthonormal columns and $S$ is invertible. The tape packs a standard complex Gaussian matrix using the machine's normal sampler. Assume the arithmetic, QR and sampler error contracts.

      Choose $t\ge0$ and $h>0$. Set $a=\sqrt2(2\sqrt n+t)$ and $K=(\|S\|_2+2)\|S^{-1}\|_2a/h$. Require $K\beta\le1/5$ and $(4\mu_Q(n)+4\sqrt n c_N+2\mu_M(n))u\le\beta$. The absolute floor $f$ satisfies $f\le\|S\|_2 h$ and $f\sqrt n\le h$. The range covers $2(\|S\|_2+1)a$.
    accuracy: |-
      Except with probability at most $2e^{-t^2/2}+r^2 h^2$, the same counted run meets its word and resource specification and stores $\widehat Q$ with $\|UW-\widehat Q\|_2\le6K\beta$ for some unitary $r\times r$ matrix $W$.
    sources:
    - decl:NLAlib.Deflation.deflateAlgorithm
    - decl:NLAlib.Deflation.deflateClaim
    - |-
      decl:NLAlib.Deflation.measureReal_not_accepts_packedGaussianTape_le_of_hasLaw_complexGaussianMatrix
    finite_execution:
      source: decl:NLAlib.Ops.RandomizedClaim.holds_finite
      statement: |-
        Fix the input and machine limits before sampling. The backend must pass index and word admission, have room for the certified resident payload and unit-cost instruction budget, and satisfy the claim's arithmetic and interpretation hypotheses. Its finite primitive contracts must hold on every tape of the specified law. The probability that the bounded run fails to return within its limits with the stated basis error is at most $2e^{-t^2/2}+r^2h^2$. [Randomized claim](/explore/library/declarations/NLAlib.Deflation.deflateClaim/)
::: end-implementation-theorem

## Mathematical method

{{ generated:mathematical-method }}
