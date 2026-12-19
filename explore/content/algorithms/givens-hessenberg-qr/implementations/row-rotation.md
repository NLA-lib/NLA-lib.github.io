---
kind: implementation
id: row-rotation
algorithm: givens-hessenberg-qr
title: Stored adjacent-row rotation kernel
summary: An actual in-place scalar Routine for one rotation, not a complete QR factorization driver.
status: ready
sections_collapsed: true
implementation_declarations:
- NLAlib.rotateRowsRoutine
- NLAlib.rotateRows
- NLAlib.rotateRowsWithScratch
- NLAlib.rotateLeftWithScratch
- NLAlib.leftInstructions
arithmetic_models:
- id: exact
  analyses: [givens-hessenberg-qr/exact]
  arithmetic: exact
  program: stored-scalar
---

::: implementation
schema: implementation/v1
id: row-update
label: Main theorem
title: Applying one adjacent-row rotation
procedure:
  input:
  - name: $\mathbf{A}$
    type: Stored complex $n\times n$ matrix
  - name: $k$
    type: Index of the first rotated row, with $k+1<n$
  - name: $c,s$
    type: Two complex rotation coefficients, each stored as a word pair
  output:
  - name: $\mathbf{A}$
    type: Updated matrix in its original buffer
    details: The coefficient words and tape position are preserved.
  algorithm: |-
    ```text
    allocate T[10]
    for j = 0,...,n-1:
        save both results in T using real scalar instructions:
            x_new = c*A[k,j] + s*A[k+1,j]
            y_new = -conjugate(s)*A[k,j] + conjugate(c)*A[k+1,j]
        write x_new, y_new to rows k,k+1 of column j
    release T
    return A
    ```
  algorithm_sources:
  - decl:NLAlib.rotateRowsRoutine
  - decl:NLAlib.rotateRowsWithScratch
models:
  exact:
    contract:
      model_note: The row-update theorem specializes to [exact real scalar arithmetic](/explore/operation-models/real-scalar/#exact-real).
        The caller supplies the rotation coefficients.
    work:
      cost: The loop visits each column once. The update count and scratch size follow from the loop and its allocation.
        The write theorem describes which buffers can change.
      operations:
      - name: Adjacent pair update
        count: $n$
        unit: pair updates
        guarantee: Applies the given complex rotation using real scalar arithmetic.
    space:
      storage:
      - name: Real words
        count: $10$ scratch
        details: A single ten-word temporary is reused. The matrix occupies $2n^2$ words and each coefficient view spans
          two.
    evidence:
      cost_sources:
      - decl:NLAlib.rotateRowsWithScratch
      - decl:NLAlib.rotateRows_writes
    result:
      assumptions: Supply valid matrix and coefficient views on an exact real scalar machine. The matrix is disjoint
        from each coefficient view; the two views may overlap.
      accuracy: The stored result is exactly $\mathbf{G}(c,s)\mathbf{A}$. Unitarity additionally needs normalized coefficients.
        This kernel takes its coefficients as input.
      sources:
      - decl:NLAlib.rotateRows_writes
      - decl:NLAlib.rotateRowsRoutine_meets
::: end-implementation

## @background

{{ generated:mathematical-method }}

## @procedure

This is a **component kernel**. The caller provides a square complex $n\times n$ matrix, adjacent row index $k$ with $k+1<n$, and two already-stored complex coefficients $c,s$. It does not choose coefficients, loop over QR columns, or return factors $\mathbf{Q},\mathbf{R}$.

Complex entries use two real words, in column-major order: the pair at matrix entry $(i,j)$ begins at offset $2(jn+i)$. The matrix must be spatially disjoint from each two-word coefficient view; the coefficient views may overlap each other. The routine overwrites only the matrix, allocating and releasing one ten-word scratch block.

The displayed complex expressions describe the exact model. The source disclosure gives the actual real multiplication, addition, negation and copy order used on a machine; both outputs are formed before either input is overwritten.

{{ generated:implementation-source }}

## @contract

{{ generated:arithmetic-model-selector }}

The exact guarantee assumes `IsScalar M I` and `ExactModel id M`, with real machine words encoding the real and imaginary parts of complex entries. There is also an any-machine routine judgment below: it identifies the words computed by that machine and does not assert a rounding-error bound.

## @resources

The listing performs $n$ pair-rotation calls, reusing ten scoped scratch words for the entire loop. Caller storage is a $2n^2$-word matrix and two two-word coefficient views, subject to the separation above. This is a structural description of the actual listing; no closed total Ops instruction bound, native memory-byte estimate, or QR factorization cost is asserted here.

## @results

::: theorem decl:NLAlib.rotateRows_writes name="Exact stored left rotation"
Under exact scalar arithmetic, valid stored matrix and coefficient views, $k+1<n$, and the stated separation, the terminating scoped program stores $\mathbf{G}(c,s)\mathbf{A}$. It preserves the tape position and confines its writes to the matrix. This algebraic equality holds for arbitrary coefficients; the rotation is unitary only when the coefficients satisfy the corresponding normalization condition.
:::

::: theorem decl:NLAlib.rotateRowsRoutine_meets name="Routine specification on any scalar machine"
For any scalar machine, the actual routine meets `rotateRowsSpec M`: the output words encode `machineRowRotation M` using the stored coefficients. This theorem supplies the routine's input/output and confinement contract; exact matrix multiplication follows under the additional exact-model hypothesis above.
:::

## @coverage

This page does not offer a rounded error model, a computed-coefficient guarantee, a complete Givens QR driver, or combined factorization work and scratch bounds. Stored column and subrange rotation routines also exist; this listing is specifically the full adjacent-row update.
