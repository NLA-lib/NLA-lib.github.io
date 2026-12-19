---
uid: bdb01f1d-e2fe-40f3-85be-548d3b9c3385
kind: index
id: coverage
title: Where to find algorithm guarantees
summary: A method-by-method review of mathematical results, program guarantees and gaps in the Explorer.
status: ready
---

Use the [Explorer map](/explore/map/) to browse by task or arithmetic model. This review groups methods by where their results appear. A method can have both mathematical and program guarantees. Check the chosen implementation for the assumptions that apply to a particular run.


## Reference implementations

- [Ordinary CG](/explore/algorithms/conjugate-gradient/implementations/ordinary/) shows how a change of arithmetic model affects inputs, costs and the link to exact or perturbed theory.
- Late-truncated generalized Nyström pairs [supplied sketches](/explore/algorithms/late-truncated-generalized-nystrom/implementations/batched/) with [Gaussian tape draws](/explore/algorithms/late-truncated-generalized-nystrom/implementations/gaussian/). Compare the identical matrix requests and the additional sampling and scratch costs.
- [Shah’s EIGH](/explore/algorithms/hermitian-spectral-bisection/implementations/shah-eigh/) shows how a shared accuracy analysis applies under supplied kernel contracts and a linked scalar implementation.

## Dedicated mathematical analyses

- [Conjugate gradient (CG)](/explore/algorithms/conjugate-gradient/) — Exact optimality, the CG–Lanczos correspondence and perturbed recurrences.
- [Lanczos process](/explore/algorithms/lanczos/) — Exact and perturbed recurrences, reorthogonalization and Ritz value approximation.
- [Lanczos matrix-function approximation](/explore/algorithms/lanczos-matrix-function/) — Function approximation for exact and perturbed runs.
- [Lanczos quadrature](/explore/algorithms/lanczos-quadrature/) — Quadrature error for exact and perturbed runs.
- [Stochastic Lanczos quadrature](/explore/algorithms/stochastic-lanczos-quadrature/) — Stochastic estimation error with Lanczos quadrature.
- [Hermitian spectral bisection](/explore/algorithms/hermitian-spectral-bisection/) — [Shah’s EIGH](/explore/algorithms/hermitian-spectral-bisection/analyses/shah-eigh/) gives a global accuracy theorem and two precision bounds. The supplied-radius and automatic routines have separate program guarantees.

### Additional analyses from implementation results

- [Block CG](/explore/algorithms/block-conjugate-gradient/) — Exact pseudoinverse recurrence, residual identity and block Krylov membership.
- [Full orthogonalization method (FOM)](/explore/algorithms/fom/) — Galerkin iterate, breakdown handling and agreement with CG for positive definite inputs.
- [LSQR](/explore/algorithms/lsqr/) — Exact iterates and a formula for the normal residual, including at breakdown.
- [LSMR](/explore/algorithms/lsmr/) — Exact iterates and Krylov membership of the iterate and search direction.
- [Complex Schur decomposition by spectral subdivision](/explore/algorithms/complex-schur-spectral-subdivision/) — Spectral separation, checked Schur output and work bounds for the subdivision program.
- [Inverse iteration](/explore/algorithms/inverse-iteration/) — Contraction of the small-block eigenvalue search. This leaves general inverse iteration convergence as a separate question.
- [Hermitian LDL factorization](/explore/algorithms/ldl/) — Exact factorization under the routine’s pivot assumptions.
- [PLUQ factorization](/explore/algorithms/pluq/) — LU after permutation. The routines justify their pivot logs.
- [Early-and-late-truncated RSVD](/explore/algorithms/early-and-late-truncated-rsvd/) — Selected range and optimality inside the projected space. A combined error bound remains open.

### Linear systems and Krylov spaces

- [Arnoldi process](/explore/algorithms/arnoldi/) — Basis, Hessenberg relation, breakdown and Krylov span.
- [Golub–Kahan process](/explore/algorithms/golub-kahan/) — Bidiagonalization, block band structure and Krylov range.
- [CGLS](/explore/algorithms/cgls/) — Conjugate gradients applied to the normal equations.
- [GMRES](/explore/algorithms/gmres/) — Residual minimization, convergence bounds and [residual certificates for stopping tests](/explore/algorithms/gmres/analyses/residual-certificates/).
- [MINRES](/explore/algorithms/minres/) — Residual polynomials, Chebyshev bounds and outlier estimates.
- [Preconditioned CG (PCG)](/explore/algorithms/preconditioned-conjugate-gradient/) — Orthogonality, optimality, termination and convergence bounds.
- [Preconditioned MINRES](/explore/algorithms/preconditioned-minres/) — Preconditioned Lanczos relation, optimality and convergence bounds.
- [Iterative refinement](/explore/algorithms/iterative-refinement/) — Propagation of forward error across correction steps.
- [Stein doubling](/explore/algorithms/stein-doubling/) — Residual and error after doubling the number of terms in the solution series.
- [Landweber iteration](/explore/algorithms/landweber-iteration/) — Spectral filter of the iterate.
- [Richardson iteration](/explore/algorithms/richardson-iteration/) — Convergence from the spectrum of the preconditioned operator.
- [Randomized Kaczmarz](/explore/algorithms/randomized-kaczmarz/) — Convergence for consistent, inconsistent and rank-deficient systems.

### Factorizations and orthogonal transformations

- [Cholesky factorization](/explore/algorithms/cholesky/) — Existence and backward error.
- [Givens QR of an upper Hessenberg matrix](/explore/algorithms/givens-hessenberg-qr/) — QR factorization by plane rotations.
- [Gram–Schmidt orthogonalization](/explore/algorithms/gram-schmidt/) — Orthogonalization and the effect of a second pass.
- [Hessenberg reduction](/explore/algorithms/hessenberg-reduction/) — Orthogonal reduction and Hessenberg structure.
- [Householder QR factorization](/explore/algorithms/householder-qr/) — Reconstruction and properties of the Householder factors.
- [LU factorization](/explore/algorithms/lu/) — Existence and row inclusion.
- [Pivoted Cholesky](/explore/algorithms/pivoted-cholesky/) — Rank detection.
- [PLU factorization](/explore/algorithms/plu/) — Success of partial pivoting and sharp growth bounds.
- [QR factorization](/explore/algorithms/qr/) — Givens factorization and least squares.
- [Singular-value decomposition](/explore/algorithms/svd/) — Existence, uniqueness properties and best low-rank approximation in two norms.

### Eigenvalues and matrix functions

- [Randomized subspace extraction (deflation)](/explore/algorithms/deflation/) — Deterministic and randomized deflation accuracy.
- [Newton iteration for the matrix sign](/explore/algorithms/matrix-sign-newton/) — Exact Newton iterates.
- [Newton–Schulz iteration for the matrix sign](/explore/algorithms/matrix-sign-newton-schulz/) — Sign approximation accuracy and convergence under perturbations.
- [Polynomial polar iteration](/explore/algorithms/polar-minimax-polynomial/) — Error of the greedy minimax iteration.
- [Newton polar iteration](/explore/algorithms/polar-newton/) — Closed form of the Newton iterates.
- [Newton–Schulz polar iteration](/explore/algorithms/polar-newton-schulz/) — Singular directions under the inverse-free iteration.
- [Power iteration](/explore/algorithms/power-iteration/) — Power iteration and random starts.
- [Hessenberg shifted QR (BGS)](/explore/algorithms/qr-iteration/) — Decoupling and the Ritz value dichotomy for shifted QR.

### Randomized approximation

- [Range-finder approximation (RSVD)](/explore/algorithms/randomized-svd/) — Range-finder structure, expected error, tails and a lower bound.
- [Early-truncated RSVD](/explore/algorithms/early-truncated-rsvd/) — Early truncation structure and a lower bound.
- [Late-truncated RSVD](/explore/algorithms/late-truncated-rsvd/) — Frobenius error identity for the final truncation.
- [Filtered RSVD](/explore/algorithms/filtered-randomized-svd/) — Expected error of the filtered range finder.
- [Generalized Nyström (GN)](/explore/algorithms/generalized-nystrom/) — Expected error, tails and a lower bound.
- [Early-truncated GN](/explore/algorithms/early-truncated-generalized-nystrom/) — Early truncation of the generalized Nyström approximation.
- [Late-truncated GN](/explore/algorithms/late-truncated-generalized-nystrom/) — Expected error and a lower bound.
- [Nyström approximation](/explore/algorithms/nystrom/) — Structural bounds, expected error and hard instances.
- [Nyström subspace iteration (NysSI)](/explore/algorithms/nyssi/) — Gapped and gapless error estimates.
- [Late-truncated NysSI](/explore/algorithms/late-truncated-nyssi/) — Gapped error after final truncation.
- [Nyström block Krylov iteration (NysBKI)](/explore/algorithms/nystrom-bki/) — Gapped and gapless estimates and a simulated block construction.
- [Late-truncated NysBKI](/explore/algorithms/late-truncated-nystrom-bki/) — Gapped error after final truncation.
- [Randomized subspace iteration (RSI)](/explore/algorithms/rsi/) — Error estimates with and without a singular value gap.
- [Late-truncated RSI](/explore/algorithms/late-truncated-rsi/) — Gapped and gapless estimates after final truncation.
- [Randomized block Krylov iteration (RBKI)](/explore/algorithms/rbki/) — Gap dependence, block size and multiplicity effects.
- [Late-truncated RBKI](/explore/algorithms/late-truncated-rbki/) — Error after truncation for multiple block sizes and norms.
- [Two-space block Krylov (BCW)](/explore/algorithms/rbki-sum/) — Frobenius and Schatten error bounds for the two-space method.

### Sketching and estimation

- [CountSketch](/explore/algorithms/countsketch/) — Moment, embedding and approximate multiplication bounds.
- [Subsampled randomized Hadamard transform](/explore/algorithms/srht/) — Flattening, embedding, multiplication and projection-cost bounds.
- [Iterative sketching](/explore/algorithms/iterative-sketching/) — Error propagation under repeated sketching.
- [Sketch-and-precondition least squares](/explore/algorithms/sketch-and-precondition/) — Least-squares reduction and convergence with a sketch preconditioner.
- [Sketch-and-project](/explore/algorithms/sketch-and-project/) — Iteration bound for sketch-and-project.
- [Sketch-and-solve least squares](/explore/algorithms/sketch-and-solve/) — Least-squares error decomposition, expectation and a lower bound.
- [Girard–Hutchinson trace estimator](/explore/algorithms/girard-hutchinson/) — Unbiasedness, variance and tail estimates for trace estimation.
- [Hutch++](/explore/algorithms/hutchpp/) — Relative error, tails, unbiasedness and variance.
- [Probe spectral estimation](/explore/algorithms/probe-spectral-estimation/) — Unbiased spectral measures and concentration of spectral estimates.

## Outline

- [Jacobi eigenvalue method](/explore/algorithms/jacobi-eigenvalue/) — The overview describes the method. No theorem or ready implementation appears on this path.
