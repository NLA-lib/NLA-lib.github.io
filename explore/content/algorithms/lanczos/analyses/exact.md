---
uid: b6808641-08c2-4cbb-bbf3-2bc64575c394
kind: analysis
id: exact
algorithm: lanczos
title: Exact Lanczos
summary: How three terms generate the Krylov basis and why the process stops at the grade.
status: ready
order: 0
theory: [krylov-spaces, spectral-theory, orthogonal-polynomials]
---

For a Hermitian matrix, each new direction can be computed using only the current and previous directions. Orthogonality to the rest of the basis follows from symmetry.

## Basis and compression

{{ statement:lanczos-process-d9e8ae48 }}

{{ statement:lanczos-tridiagonal }}

## Recurrence and breakdown

Start with $\mathbf{q}_0=\mathbf{0}$ and $\beta_0=0$. For $\mathbf{b}\ne\mathbf{0}$, take $\mathbf{q}_1=\mathbf{b}/\|\mathbf{b}\|_2$. With one-based column indices the recurrence reads

$$\mathbf{A}\mathbf{q}_j
=\beta_{j-1}\mathbf{q}_{j-1}+\alpha_j\mathbf{q}_j+\beta_j\mathbf{q}_{j+1}.$$

{{ statement:entry-47f2341b-17b2-504e-bd55-4c359ec0b529 }}

{{ statement:entry-669489a7-9aab-5484-83a4-7000f72d2e29 }}

If the starting vector is zero, the grade is zero. After breakdown, the library pads the basis with zeros. Only the columns through the grade form an orthonormal family.

## Orthogonal polynomials

Applying the three-term recurrence to polynomials gives another description of the same basis. The tridiagonal entries are the recurrence coefficients for the spectral measure seen from the starting vector.

{{ statement:entry-2f759b79-435c-58b7-b69c-f032ceaf5a21 }}

{{ statement:entry-b629a0e9-a95d-52f2-8a4f-f462a3a50aac }}

## Applications to implementations

{{ generated:analysis-applications }}

## Analyses using these results

{{ generated:analysis-dependents }}

## Mathematical background

{{ generated:theory }}
