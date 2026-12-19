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
  analyses: [deflation/bounds]
  custom_model: true
  guarantees: >-
    Each sample reads the next tape word. Matrix multiplication and full QR implement the supplied word maps. The output copies the first $r$ columns of the returned basis.
  title: Stored-word operations
- id: gaussian
  analyses: [deflation/bounds]
  custom_model: true
  guarantees: >-
    Pairs of real draws form a standard complex Gaussian sketch under the tape-law assumption. The sampler, matrix product and full QR obey the stated range and normwise error bounds with factors $c_N,\mu_M(n),\mu_Q(n)$. The output copies the first $r$ basis columns.
  title: Accurate primitives and Gaussian samples
---

::: implementation
schema: implementation/v1
id: sampled-deflation
label: Main theorem
title: Gaussian subspace extraction
procedure:
  input:
  - name: $\mathbf{P}$
    type: Stored complex $n\times n$ matrix
  - name: $r$
    type: Requested basis dimension, $0\le r\le n$
  output:
  - name: Basis
    type: Separate complex $n\times r$ output block
    details: The input words are preserved and the tape advances by $2n^2$ words.
  algorithm: |-
    1. Read two real samples per entry into a complex $n\times n$ matrix $\mathbf{G}$.
    2. Compute $\mathbf{Y}\gets \mathbf{P}\mathbf{G}$ and the full square factorization $(\mathbf{Q},\mathbf{R})\gets\operatorname{qr}(\mathbf{Y})$.
    3. Copy columns $1,\ldots,r$ of $\mathbf{Q}$ into the $n\times r$ output buffer.
  algorithm_sources:
  - decl:NLAlib.Deflation.program
  - decl:NLAlib.Deflation.apply
work:
  cost: Static work, span and peak space charge the supplied matrix primitive work and workspace functions.
  operations:
  - name: Scalar sample reads
    primitive: tape-draw
    count: $2n^2$
    guarantee: Two real samples per complex entry.
  - name: Square matrix primitives
    count: 1 multiply, 1 QR
    guarantee: Both operate at order $n$, including when $r<n$.
  - name: Output copy
    primitive: entry-copy
    count: $nr$ complex entries
    guarantee: Copy the requested columns.
space:
  storage:
  - name: Input and output
    count: $2n^2+2nr$ real words
    details: Column-major complex entries occupy two words.
  - name: Scoped matrices
    count: $8n^2$ real words
    details: The program allocates four square buffers for $\mathbf{G},\mathbf{Y},\mathbf{Q},\mathbf{R}$. The static
      peak also accounts for nested workspace.
evidence:
  cost_sources:
  - decl:NLAlib.Deflation.staticBudget
  - decl:NLAlib.Deflation.initialBytes_problem
models:
  word:
    contract:
      model_note: The program consumes tape words and calls supplied packed-complex multiplication and full QR with caller-supplied
        prices. The catalog dense factorization guarantees apply to real matrices.
    result:
      assumptions: Supply valid buffers at admitted sizes, $r\le n$ and the functional contracts for matrix multiplication
        and QR.
      accuracy: On every tape, the program terminates within its resource bounds and stores exactly the leading columns
        returned by the chosen QR on the sampled product.
      sources:
      - decl:NLAlib.Deflation.deflateAlgorithm
      - decl:NLAlib.Deflation.wordSpecification
  gaussian:
    contract:
      model_note: The same packed-complex kernels are used here. The accuracy result adds kernel error bounds and a Gaussian
        law for the tape.
    result:
      assumptions: |-
        The decoded input is within $\beta\le1$ in spectral norm of $\mathbf{U}\mathbf{S}\mathbf{V}^{\mathsf H}$, where $\mathbf{U},\mathbf{V}$ have orthonormal columns and $\mathbf{S}$ is invertible. The tape packs a standard complex Gaussian matrix using the machine's normal sampler. Assume the arithmetic, QR and sampler error contracts.

        Choose $t\ge0$ and $h>0$. Set $a=\sqrt2(2\sqrt n+t)$ and $K=(\|\mathbf{S}\|_2+2)\|\mathbf{S}^{-1}\|_2a/h$. Require $K\beta\le1/5$ and $(4\mu_Q(n)+4\sqrt n c_N+2\mu_M(n))u\le\beta$. The absolute floor $f$ satisfies $f\le\|\mathbf{S}\|_2 h$ and $f\sqrt n\le h$. The range covers $2(\|\mathbf{S}\|_2+1)a$.
      accuracy: Except with probability at most $2e^{-t^2/2}+r^2 h^2$, the same counted run meets its word and resource
        specification and stores $\widehat{\mathbf{Q}}$ with $\|\mathbf{U}W-\widehat{\mathbf{Q}}\|_2\le6K\beta$ for some
        unitary $r\times r$ matrix $W$.
      finite_execution:
        source: decl:NLAlib.Ops.RandomizedClaim.holds_finite
        statement: Fix the input and machine limits before sampling. The backend must pass index and word admission,
          have room for the certified resident payload and unit-cost instruction budget, and satisfy the claim's arithmetic
          and interpretation hypotheses. Its finite primitive contracts must hold on every tape of the specified law.
          The probability that the bounded run fails to return within its limits with the stated basis error is at most
          $2e^{-t^2/2}+r^2h^2$. [Randomized claim](/explore/library/declarations/NLAlib.Deflation.deflateClaim/)
      sources:
      - decl:NLAlib.Deflation.deflateAlgorithm
      - decl:NLAlib.Deflation.deflateClaim
      - decl:NLAlib.Deflation.measureReal_not_accepts_packedGaussianTape_le_of_hasLaw_complexGaussianMatrix
::: end-implementation

## @background

{{ generated:mathematical-method }}
