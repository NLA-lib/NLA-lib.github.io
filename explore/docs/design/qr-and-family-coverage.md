# QR and remaining family coverage

Reviewed on 2026-12-01 against published library
`e207eefa3d0c91354b42affc0bfcd982a3b05807`. This inventory separates an
unwritten explorer presentation from an algorithm that still needs a stored
program and its execution certificate. A page status is not a proof inventory.

## QR coverage

The matrix-factorization task and QR overview should lead readers to each
construction without suggesting identical implementation guarantees:

- Classical Gram–Schmidt: `Ops/Examples/CgsQR.lean` stores Q and the upper
  triangle of R, with an actual routine contract, primitive-call and scratch
  bounds, and a conditional componentwise backward reconstruction bound.
  Entries below the diagonal are preserved, not initialized. The backward
  bound requires nonzero computed diagonal entries; it is not an orthogonality
  bound in terms of the input condition number.
- Modified Gram–Schmidt: the in-place program in
  `Matrix/Factorizations/MGS/` returns basis columns, leaving dependent
  columns zero. Its exact scalar lowering is a distinct implementation of
  the vector-primitive program. This endpoint does not store R.
- Two-pass classical Gram–Schmidt: the basis-extension routine reduces an
  incoming block against an existing basis and newly accepted columns, with
  threshold deflation. Its exact and rounded contracts must remain distinct
  from a complete dense QR driver.
- Householder: `Matrix/Factorizations/Householder.lean` constructs full Q
  and upper-trapezoidal R mathematically, and thin QR when the matrix is tall.
  It is not a stored Ops driver or a rounded execution theorem.
- Givens: `Matrix/Factorizations/GivensHessenberg.lean` constructs QR for
  upper-Hessenberg matrices. `Matrix/FinitePrecision/GivensPrograms.lean`
  separately implements stored scalar rotation kernels. Their machine-write
  contracts do not certify a complete general dense QR driver.

## Substantial implementation projects still to review or build

The following drivers were not found in the reviewed snapshot. This is a
bounded source audit, not a claim that no differently named routine exists.

| Family | Existing material | Missing driver or composition |
| --- | --- | --- |
| Symmetric indefinite LDL | Exact unpivoted LDL, obtained from LU, under nonzero original Gaussian pivots | Symmetric pivot selection with one-by-one and two-by-two blocks, such as Bunch–Kaufman |
| Column-pivoted and strong rank-revealing QR | `Matrix/Factorizations/RankRevealing.lean` has rank-revealing certificates, bounds and maximum-volume existence | Stored column pivoting and a driver that establishes the rank-revealing certificate |
| Classical dense SVD | `Matrix/Spectral/SVD.lean` has existence and noncomputable factors; Golub–Kahan supplies related programs | A complete stored classical dense SVD solver, including its reduction and small bidiagonal solve |
| Least-squares solvers | QR mathematics, triangular-solve pieces, and LSQR/CGLS mathematical pages | Reviewed end-to-end stored QR least-squares composition and stored LSQR/CGLS drivers |
| Sparse direct methods | Dense LU/Cholesky and unrelated sparse sketching | Symbolic factorization, elimination ordering, and sparse numeric LU/Cholesky drivers |
| GMRES and MINRES | Exact Arnoldi–Givens/back-substitution correspondence and MINRES recurrence equivalence | Stored Ops drivers and execution/resource/rounding contracts for those recurrences |

## Existing programs with high-value presentation gaps

These are better suited to the next explorer pass than being described as new
algorithm implementations:

1. **Hessenberg reduction.** `Eigensolvers/HessenbergReduction.lean` contains
   the bottom-up rounded scalar `hessenbergReduceLast`, its rotation log,
   termination, machine-write correspondence and backward stability. The
   overview's exact top-down mathematical construction is a different program.
2. **Block Golub–Kahan.** `Krylov/GolubKahan/Band/Certification.lean` contains
   a fixed program, exact certificate, primitive counts and closed scratch.
   The linked/stored-extension and finite-precision run results need a careful
   bridge audit before being promoted to driver accuracy guarantees.
3. **Newton–Schulz matrix sign.** `Eigensolvers/Sign/Alg.lean` and `Routine.lean`
   provide a capped program and routine judgment with matrix multiplication
   as a primitive. Termination at the cap does not itself imply convergence.
4. **Rounded PCG and Lanczos.** Existing stored certificates still need readable
   model-specific guarantees, as recorded in the implementation presentation
   review.
5. **Randomized low-rank methods.** Several RSVD presentations remain
   placeholders despite substantial error theory. Review their actual execution
   certificates separately rather than treating mathematical bounds as stored
   implementation guarantees.

The recommended next sequence is Hessenberg reduction and block Golub–Kahan
presentation, followed by stored Householder/general Givens QR and column
pivoting. Symmetric indefinite LDL and classical dense SVD are separate larger
implementation projects.
