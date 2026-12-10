---
uid: 5ef0210b-79e1-51fb-8b4a-e3af2ab9dd4c
kind: algorithm
id: qr
title: QR factorization
summary: Factor a matrix into an orthogonal basis and a triangular factor.
status: ready
order: 23
theory:
- subspaces
- matrix-factorization-theory
families:
- matrix-factorizations
library_results: false
result_ids:
- givens-qr
- least-squares-qr
---

Factor a real or complex matrix into an orthogonal or unitary basis and a triangular factor. The factorization definition is shared by several algorithms; their execution guarantees depend on the particular routine and arithmetic model.

## Ways to compute QR

| Method | Coverage in this explorer |
| --- | --- |
| [Householder QR](/explore/algorithms/householder-qr/) | Complete exact mathematical recurrence and full/thin QR proofs for arbitrary rectangular input; no stored scalar driver is presented. |
| [Givens Hessenberg QR](/explore/algorithms/givens-hessenberg-qr/) | Exact thin QR for tall upper Hessenberg input, plus a stored adjacent-row rotation component. |
| [Full Givens QR](/explore/library/declarations/NLAlib.GivensQR.program/) | Scalar Ops routine for rectangular complex input, with a backward-error theorem for both returned factors. |
| [Gram–Schmidt](/explore/algorithms/gram-schmidt/) | Classical, modified, and two-pass basis-extension programs; each page specifies whether its output includes a triangular factor. |

These are factorization methods. [Hessenberg shifted QR (BGS)](/explore/algorithms/qr-iteration/) uses QR steps to solve an eigenvalue problem and has separate end-to-end programs and guarantees.

## Implementations

{{ generated:implementations }}

For full Givens QR, let $\widehat{\mathbf Q},\widehat{\mathbf R}$ be the computed factors and $d=\max(m,n)$. Under the relative scalar model with $0\le u\le1/100$ and an exact unit literal, there are a unitary $\mathbf U$ and a perturbation $\Delta\mathbf A$ such that $\mathbf A+\Delta\mathbf A=\mathbf U\widehat{\mathbf R}$. The returned $\widehat{\mathbf R}$ is upper trapezoidal. If $24d^2u\le1/2$, then $\|\Delta\mathbf A\|_2\le48d^2u\|\mathbf A\|_2$ and $\|\widehat{\mathbf Q}-\mathbf U\|_2\le48d^2u$. [Program theorem](/explore/library/declarations/NLAlib.GivensQR.program_backward/) · [Coefficient bound](/explore/library/declarations/NLAlib.RectangularGivensQR.errorCoefficient_le/)

## Definition

{{ statement:qr-factorization-adb72f11 }}



## Results

{{ generated:results }}

## Used by other algorithms

{{ generated:applications }}

## Mathematical background

{{ generated:theory }}

## Appears under these tasks

{{ generated:task-membership }}

## Family

{{ generated:families }}
