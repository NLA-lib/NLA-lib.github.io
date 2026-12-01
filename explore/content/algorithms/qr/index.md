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
| [Givens Hessenberg QR](/explore/algorithms/givens-hessenberg-qr/) | Exact thin QR for tall upper Hessenberg input, plus a stored adjacent-row rotation component. A general dense Givens driver is not presented. |
| [Gram–Schmidt](/explore/algorithms/gram-schmidt/) | Classical, modified, and two-pass basis-extension programs; each page specifies whether its output includes a triangular factor. |

These are factorization methods. [Hessenberg shifted QR (BGS)](/explore/algorithms/qr-iteration/) uses QR steps to solve an eigenvalue problem and has separate end-to-end programs and guarantees.

## Implementations

{{ generated:implementations }}

The method links above contain the reviewed constructions and component programs. A mathematical QR theorem does not establish a stored implementation, an operation count, or a rounding-error guarantee for every method.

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
