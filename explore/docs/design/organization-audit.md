# Explorer organization audit

Scope: every authored page in this checkout; source selectors checked against the selected library snapshot.

The checks cover organization, evidence placement and local section links. Natural-language formulas still require mathematical review.

## Decisions

- Algorithms is a task index. Each task owns its groups, order, descriptions, and method placements.
- A method has one canonical URL. Groups can differ across tasks without cloning its definition, analysis, or implementations.
- Existing global family pages remain conceptual references; they do not impose a taxonomy on every task.
- Composed methods link to shared components. QR factorization and QR eigenvalue iteration have distinct identities.
- Theory hubs navigate to subtopics. Leaf selections avoid collecting all algorithm programs from broad source directories.
- Method result selections exclude relatives and arithmetic-specific implementation results where identified.
- Empty generated sections are omitted.

## Existing proof coverage

649 of 649 extracted result groups are connected to curated method or theory pages. All remain available in Library.

422 authored theorem blocks present readable statements with extracted Lean evidence; generated CG arithmetic statements are additional. Linked result groups are not counted as newly authored statements.

## Inventory

72 algorithm pages, 79 analysis pages, 8 family pages, 1 home pages, 92 implementation pages, 10 index pages, 10 task pages, 36 theory pages.

### Arnoldi process (algorithm)

[algorithms/arnoldi/index.md](../../content/algorithms/arnoldi/index.md) · `/explore/algorithms/arnoldi/`

One canonical method; placements: eigenvalues/krylov, krylov-factorizations/factorizations. Implementations: ordinary. Components: gram-schmidt. Curated status: outline.

### Block CG (algorithm)

[algorithms/block-conjugate-gradient/index.md](../../content/algorithms/block-conjugate-gradient/index.md) · `/explore/algorithms/block-conjugate-gradient/`

One canonical method; placements: linear-systems/galerkin. Implementations: batched. Curated status: outline.

### CGLS (algorithm)

[algorithms/cgls/index.md](../../content/algorithms/cgls/index.md) · `/explore/algorithms/cgls/`

One canonical method; placements: least-squares/krylov. Implementations: none curated. Components: conjugate-gradient. Curated status: outline.

### Cholesky factorization (algorithm)

[algorithms/cholesky/index.md](../../content/algorithms/cholesky/index.md) · `/explore/algorithms/cholesky/`

One canonical method; placements: linear-systems/direct, matrix-factorizations/triangular. Implementations: blocked, right-looking, semidefinite. Curated status: ready.

### Complex Schur decomposition by spectral subdivision (algorithm)

[algorithms/complex-schur-spectral-subdivision/index.md](../../content/algorithms/complex-schur-spectral-subdivision/index.md) · `/explore/algorithms/complex-schur-spectral-subdivision/`

One canonical method; placements: eigenvalues/spectral-splitting. Implementations: colbrook-schur. Curated status: ready.

### Conjugate gradient (CG) (algorithm)

[algorithms/conjugate-gradient/index.md](../../content/algorithms/conjugate-gradient/index.md) · `/explore/algorithms/conjugate-gradient/`

One canonical method; placements: linear-systems/galerkin. Implementations: full-reorthogonalization, ordinary. Curated status: ready.

### CountSketch (algorithm)

[algorithms/countsketch/index.md](../../content/algorithms/countsketch/index.md) · `/explore/algorithms/countsketch/`

One canonical method; placements: sketching/sparse. Implementations: none curated. Curated status: outline.

### Early-and-late-truncated RSVD (algorithm)

[algorithms/early-and-late-truncated-rsvd/index.md](../../content/algorithms/early-and-late-truncated-rsvd/index.md) · `/explore/algorithms/early-and-late-truncated-rsvd/`

One canonical method; placements: low-rank-approximation/range-finders. Implementations: gaussian, standard. Curated status: outline.

### Early-truncated GN (algorithm)

[algorithms/early-truncated-generalized-nystrom/index.md](../../content/algorithms/early-truncated-generalized-nystrom/index.md) · `/explore/algorithms/early-truncated-generalized-nystrom/`

One canonical method; placements: low-rank-approximation/generalized-nystrom. Implementations: batched, gaussian. Curated status: outline.

### Early-truncated RSVD (algorithm)

[algorithms/early-truncated-rsvd/index.md](../../content/algorithms/early-truncated-rsvd/index.md) · `/explore/algorithms/early-truncated-rsvd/`

One canonical method; placements: low-rank-approximation/range-finders. Implementations: gaussian, standard. Curated status: outline.

### Filtered RSVD (algorithm)

[algorithms/filtered-randomized-svd/index.md](../../content/algorithms/filtered-randomized-svd/index.md) · `/explore/algorithms/filtered-randomized-svd/`

One canonical method; placements: low-rank-approximation/filtered-ranges. Implementations: none curated. Components: randomized-svd. Curated status: outline.

### Full orthogonalization method (FOM) (algorithm)

[algorithms/fom/index.md](../../content/algorithms/fom/index.md) · `/explore/algorithms/fom/`

One canonical method; placements: linear-systems/galerkin. Implementations: basis. Components: arnoldi. Curated status: outline.

### GMRES (algorithm)

[algorithms/gmres/index.md](../../content/algorithms/gmres/index.md) · `/explore/algorithms/gmres/`

One canonical method; placements: linear-systems/residual-minimization. Implementations: batched. Components: arnoldi. Curated status: outline.

### Generalized Nyström (GN) (algorithm)

[algorithms/generalized-nystrom/index.md](../../content/algorithms/generalized-nystrom/index.md) · `/explore/algorithms/generalized-nystrom/`

One canonical method; placements: low-rank-approximation/generalized-nystrom. Implementations: batched, gaussian. Curated status: outline.

### Girard–Hutchinson trace estimator (algorithm)

[algorithms/girard-hutchinson/index.md](../../content/algorithms/girard-hutchinson/index.md) · `/explore/algorithms/girard-hutchinson/`

One canonical method; placements: trace-estimation/probes. Implementations: batched. Curated status: outline.

### Givens QR of an upper Hessenberg matrix (algorithm)

[algorithms/givens-hessenberg-qr/index.md](../../content/algorithms/givens-hessenberg-qr/index.md) · `/explore/algorithms/givens-hessenberg-qr/`

One canonical method; placements: matrix-factorizations/orthogonal. Implementations: row-rotation. Curated status: ready.

### Golub–Kahan process (algorithm)

[algorithms/golub-kahan/index.md](../../content/algorithms/golub-kahan/index.md) · `/explore/algorithms/golub-kahan/`

One canonical method; placements: krylov-factorizations/factorizations. Implementations: batched, full-reorthogonalization. Components: gram-schmidt. Curated status: ready.

### Gram–Schmidt orthogonalization (algorithm)

[algorithms/gram-schmidt/index.md](../../content/algorithms/gram-schmidt/index.md) · `/explore/algorithms/gram-schmidt/`

One canonical method; placements: matrix-factorizations/orthogonal. Implementations: classical, modified, two-pass-basis-extension. Curated status: ready.

### Hermitian LDL factorization (algorithm)

[algorithms/ldl/index.md](../../content/algorithms/ldl/index.md) · `/explore/algorithms/ldl/`

One canonical method; placements: linear-systems/direct, matrix-factorizations/triangular. Implementations: standard. Curated status: ready.

### Hermitian spectral bisection (algorithm)

[algorithms/hermitian-spectral-bisection/index.md](../../content/algorithms/hermitian-spectral-bisection/index.md) · `/explore/algorithms/hermitian-spectral-bisection/`

One canonical method; placements: eigenvalues/spectral-splitting. Implementations: shah-eigh-automatic-scaling, shah-eigh. Curated status: ready.

### Hessenberg reduction (algorithm)

[algorithms/hessenberg-reduction/index.md](../../content/algorithms/hessenberg-reduction/index.md) · `/explore/algorithms/hessenberg-reduction/`

One canonical method; placements: eigenvalues/components. Implementations: bottom-up, with-accumulator. Curated status: ready.

### Hessenberg shifted QR (BGS) (algorithm)

[algorithms/qr-iteration/index.md](../../content/algorithms/qr-iteration/index.md) · `/explore/algorithms/qr-iteration/`

One canonical method; placements: eigenvalues/qr-iteration. Implementations: dense-eigendecomposition-elementary, dense-eigendecomposition, dense-schur-elementary, dense-schur, rounded-shifted-qr-elementary, rounded-shifted-qr, shifted-qr. Components: qr, hessenberg-reduction. Curated status: ready.

### Householder QR factorization (algorithm)

[algorithms/householder-qr/index.md](../../content/algorithms/householder-qr/index.md) · `/explore/algorithms/householder-qr/`

One canonical method; placements: matrix-factorizations/orthogonal. Implementations: none curated. Curated status: ready.

### Hutch++ (algorithm)

[algorithms/hutchpp/index.md](../../content/algorithms/hutchpp/index.md) · `/explore/algorithms/hutchpp/`

One canonical method; placements: trace-estimation/variance-reduction. Implementations: batched, exact-linear. Components: girard-hutchinson, qr. Curated status: outline.

### Inverse iteration (algorithm)

[algorithms/inverse-iteration/index.md](../../content/algorithms/inverse-iteration/index.md) · `/explore/algorithms/inverse-iteration/`

One canonical method; placements: eigenvalues/subspace-iteration. Implementations: small-eig-elementary, small-eig. Curated status: outline.

### Iterative refinement (algorithm)

[algorithms/iterative-refinement/index.md](../../content/algorithms/iterative-refinement/index.md) · `/explore/algorithms/iterative-refinement/`

One canonical method; placements: linear-systems/refinement. Implementations: three-operations, three-precision. Curated status: ready.

### Iterative sketching (algorithm)

[algorithms/iterative-sketching/index.md](../../content/algorithms/iterative-sketching/index.md) · `/explore/algorithms/iterative-sketching/`

One canonical method; placements: least-squares/sketched. Implementations: none curated. Curated status: outline.

### Jacobi eigenvalue method (algorithm)

[algorithms/jacobi-eigenvalue/index.md](../../content/algorithms/jacobi-eigenvalue/index.md) · `/explore/algorithms/jacobi-eigenvalue/`

One canonical method; placements: eigenvalues/jacobi. Implementations: none curated. Curated status: outline.

### LSMR (algorithm)

[algorithms/lsmr/index.md](../../content/algorithms/lsmr/index.md) · `/explore/algorithms/lsmr/`

One canonical method; placements: least-squares/krylov. Implementations: batched. Curated status: outline.

### LSQR (algorithm)

[algorithms/lsqr/index.md](../../content/algorithms/lsqr/index.md) · `/explore/algorithms/lsqr/`

One canonical method; placements: least-squares/krylov. Implementations: batched. Curated status: outline.

### LU factorization (algorithm)

[algorithms/lu/index.md](../../content/algorithms/lu/index.md) · `/explore/algorithms/lu/`

One canonical method; placements: linear-systems/direct, matrix-factorizations/triangular. Implementations: blocked, standard. Curated status: ready.

### Lanczos matrix-function approximation (algorithm)

[algorithms/lanczos-matrix-function/index.md](../../content/algorithms/lanczos-matrix-function/index.md) · `/explore/algorithms/lanczos-matrix-function/`

One canonical method; placements: matrix-functions/krylov-actions. Implementations: none curated. Components: lanczos. Curated status: ready.

### Lanczos process (algorithm)

[algorithms/lanczos/index.md](../../content/algorithms/lanczos/index.md) · `/explore/algorithms/lanczos/`

One canonical method; placements: eigenvalues/krylov, krylov-factorizations/factorizations, matrix-functions/compressions, quadrature/recurrences, trace-estimation/building-blocks. Implementations: full-reorthogonalization, ordinary, selective-reorthogonalization. Curated status: ready.

### Lanczos quadrature (algorithm)

[algorithms/lanczos-quadrature/index.md](../../content/algorithms/lanczos-quadrature/index.md) · `/explore/algorithms/lanczos-quadrature/`

One canonical method; placements: quadrature/deterministic. Implementations: none curated. Components: lanczos. Curated status: ready.

### Landweber iteration (algorithm)

[algorithms/landweber-iteration/index.md](../../content/algorithms/landweber-iteration/index.md) · `/explore/algorithms/landweber-iteration/`

One canonical method; placements: least-squares/gradient. Implementations: none curated. Curated status: outline.

### Late-truncated GN (algorithm)

[algorithms/late-truncated-generalized-nystrom/index.md](../../content/algorithms/late-truncated-generalized-nystrom/index.md) · `/explore/algorithms/late-truncated-generalized-nystrom/`

One canonical method; placements: low-rank-approximation/generalized-nystrom. Implementations: batched, gaussian. Components: generalized-nystrom. Curated status: outline.

### Late-truncated NysBKI (algorithm)

[algorithms/late-truncated-nystrom-bki/index.md](../../content/algorithms/late-truncated-nystrom-bki/index.md) · `/explore/algorithms/late-truncated-nystrom-bki/`

One canonical method; placements: low-rank-approximation/nystrom. Implementations: batched, gaussian. Components: nystrom-bki. Curated status: outline.

### Late-truncated NysSI (algorithm)

[algorithms/late-truncated-nyssi/index.md](../../content/algorithms/late-truncated-nyssi/index.md) · `/explore/algorithms/late-truncated-nyssi/`

One canonical method; placements: low-rank-approximation/nystrom. Implementations: batched, gaussian. Components: nyssi. Curated status: outline.

### Late-truncated RBKI (algorithm)

[algorithms/late-truncated-rbki/index.md](../../content/algorithms/late-truncated-rbki/index.md) · `/explore/algorithms/late-truncated-rbki/`

One canonical method; placements: low-rank-approximation/block-krylov. Implementations: batched, gaussian. Components: rbki. Curated status: outline.

### Late-truncated RSI (algorithm)

[algorithms/late-truncated-rsi/index.md](../../content/algorithms/late-truncated-rsi/index.md) · `/explore/algorithms/late-truncated-rsi/`

One canonical method; placements: low-rank-approximation/filtered-ranges. Implementations: batched, gaussian. Components: rsi. Curated status: outline.

### Late-truncated RSVD (algorithm)

[algorithms/late-truncated-rsvd/index.md](../../content/algorithms/late-truncated-rsvd/index.md) · `/explore/algorithms/late-truncated-rsvd/`

One canonical method; placements: low-rank-approximation/range-finders. Implementations: gaussian, standard. Components: randomized-svd. Curated status: outline.

### MINRES (algorithm)

[algorithms/minres/index.md](../../content/algorithms/minres/index.md) · `/explore/algorithms/minres/`

One canonical method; placements: linear-systems/residual-minimization. Implementations: full-orthogonalization, short-recurrence. Components: lanczos. Curated status: outline.

### Newton iteration for the matrix sign (algorithm)

[algorithms/matrix-sign-newton/index.md](../../content/algorithms/matrix-sign-newton/index.md) · `/explore/algorithms/matrix-sign-newton/`

One canonical method; placements: matrix-functions/matrix-iterations. Implementations: none curated. Curated status: outline.

### Newton polar iteration (algorithm)

[algorithms/polar-newton/index.md](../../content/algorithms/polar-newton/index.md) · `/explore/algorithms/polar-newton/`

One canonical method; placements: matrix-factorizations/polar. Implementations: none curated. Curated status: outline.

### Newton–Schulz iteration for the matrix sign (algorithm)

[algorithms/matrix-sign-newton-schulz/index.md](../../content/algorithms/matrix-sign-newton-schulz/index.md) · `/explore/algorithms/matrix-sign-newton-schulz/`

One canonical method; placements: matrix-functions/matrix-iterations. Implementations: capped. Curated status: ready.

### Newton–Schulz polar iteration (algorithm)

[algorithms/polar-newton-schulz/index.md](../../content/algorithms/polar-newton-schulz/index.md) · `/explore/algorithms/polar-newton-schulz/`

One canonical method; placements: matrix-factorizations/polar. Implementations: none curated. Curated status: outline.

### Nyström approximation (algorithm)

[algorithms/nystrom/index.md](../../content/algorithms/nystrom/index.md) · `/explore/algorithms/nystrom/`

One canonical method; placements: low-rank-approximation/nystrom. Implementations: batched, gaussian, truncated-batched, truncated-gaussian. Curated status: outline.

### Nyström block Krylov iteration (NysBKI) (algorithm)

[algorithms/nystrom-bki/index.md](../../content/algorithms/nystrom-bki/index.md) · `/explore/algorithms/nystrom-bki/`

One canonical method; placements: low-rank-approximation/nystrom. Implementations: batched, gaussian. Components: nystrom. Curated status: outline.

### Nyström subspace iteration (NysSI) (algorithm)

[algorithms/nyssi/index.md](../../content/algorithms/nyssi/index.md) · `/explore/algorithms/nyssi/`

One canonical method; placements: low-rank-approximation/nystrom. Implementations: batched, gaussian. Components: nystrom. Curated status: outline.

### PLU factorization (algorithm)

[algorithms/plu/index.md](../../content/algorithms/plu/index.md) · `/explore/algorithms/plu/`

One canonical method; placements: linear-systems/direct, matrix-factorizations/triangular. Implementations: scaled, standard, threshold. Curated status: ready.

### PLUQ factorization (algorithm)

[algorithms/pluq/index.md](../../content/algorithms/pluq/index.md) · `/explore/algorithms/pluq/`

One canonical method; placements: linear-systems/direct, matrix-factorizations/triangular. Implementations: complete-pivoting, rook-pivoting. Curated status: ready.

### Pivoted Cholesky (algorithm)

[algorithms/pivoted-cholesky/index.md](../../content/algorithms/pivoted-cholesky/index.md) · `/explore/algorithms/pivoted-cholesky/`

One canonical method; placements: low-rank-approximation/deterministic, matrix-factorizations/triangular. Implementations: diagonal-pivoting. Curated status: ready.

### Polynomial polar iteration (algorithm)

[algorithms/polar-minimax-polynomial/index.md](../../content/algorithms/polar-minimax-polynomial/index.md) · `/explore/algorithms/polar-minimax-polynomial/`

One canonical method; placements: matrix-factorizations/polar. Implementations: none curated. Curated status: outline.

### Power iteration (algorithm)

[algorithms/power-iteration/index.md](../../content/algorithms/power-iteration/index.md) · `/explore/algorithms/power-iteration/`

One canonical method; placements: eigenvalues/subspace-iteration. Implementations: none curated. Curated status: outline.

### Preconditioned CG (PCG) (algorithm)

[algorithms/preconditioned-conjugate-gradient/index.md](../../content/algorithms/preconditioned-conjugate-gradient/index.md) · `/explore/algorithms/preconditioned-conjugate-gradient/`

One canonical method; placements: linear-systems/galerkin. Implementations: standard, stored-rounded-zero-start. Curated status: outline.

### Preconditioned MINRES (algorithm)

[algorithms/preconditioned-minres/index.md](../../content/algorithms/preconditioned-minres/index.md) · `/explore/algorithms/preconditioned-minres/`

One canonical method; placements: linear-systems/residual-minimization. Implementations: none curated. Curated status: outline.

### Probe spectral estimation (algorithm)

[algorithms/probe-spectral-estimation/index.md](../../content/algorithms/probe-spectral-estimation/index.md) · `/explore/algorithms/probe-spectral-estimation/`

One canonical method; placements: trace-estimation/spectral-functions. Implementations: none curated. Curated status: outline.

### QR factorization (algorithm)

[algorithms/qr/index.md](../../content/algorithms/qr/index.md) · `/explore/algorithms/qr/`

One canonical method; placements: least-squares/factorizations, matrix-factorizations/orthogonal. Implementations: none curated. Curated status: ready.

### Randomized Kaczmarz (algorithm)

[algorithms/randomized-kaczmarz/index.md](../../content/algorithms/randomized-kaczmarz/index.md) · `/explore/algorithms/randomized-kaczmarz/`

One canonical method; placements: least-squares/gradient, linear-systems/random-projections. Implementations: none curated. Curated status: outline.

### Randomized block Krylov iteration (RBKI) (algorithm)

[algorithms/rbki/index.md](../../content/algorithms/rbki/index.md) · `/explore/algorithms/rbki/`

One canonical method; placements: low-rank-approximation/block-krylov. Implementations: batched, gaussian. Components: golub-kahan. Curated status: outline.

### Randomized subspace extraction (deflation) (algorithm)

[algorithms/deflation/index.md](../../content/algorithms/deflation/index.md) · `/explore/algorithms/deflation/`

One canonical method; placements: eigenvalues/components. Implementations: sampled-qr. Components: qr. Curated status: outline.

### Randomized subspace iteration (RSI) (algorithm)

[algorithms/rsi/index.md](../../content/algorithms/rsi/index.md) · `/explore/algorithms/rsi/`

One canonical method; placements: eigenvalues/subspace-iteration, low-rank-approximation/filtered-ranges. Implementations: batched, gaussian. Components: randomized-svd. Curated status: outline.

### Range-finder approximation (RSVD) (algorithm)

[algorithms/randomized-svd/index.md](../../content/algorithms/randomized-svd/index.md) · `/explore/algorithms/randomized-svd/`

One canonical method; placements: low-rank-approximation/range-finders. Implementations: gaussian, ordinary. Curated status: outline.

### Richardson iteration (algorithm)

[algorithms/richardson-iteration/index.md](../../content/algorithms/richardson-iteration/index.md) · `/explore/algorithms/richardson-iteration/`

One canonical method; placements: linear-systems/stationary. Implementations: none curated. Curated status: outline.

### Singular-value decomposition (algorithm)

[algorithms/svd/index.md](../../content/algorithms/svd/index.md) · `/explore/algorithms/svd/`

One canonical method; placements: least-squares/factorizations, low-rank-approximation/deterministic, matrix-factorizations/singular-values. Implementations: none curated. Curated status: outline.

### Sketch-and-precondition least squares (algorithm)

[algorithms/sketch-and-precondition/index.md](../../content/algorithms/sketch-and-precondition/index.md) · `/explore/algorithms/sketch-and-precondition/`

One canonical method; placements: least-squares/sketched. Implementations: none curated. Curated status: outline.

### Sketch-and-project (algorithm)

[algorithms/sketch-and-project/index.md](../../content/algorithms/sketch-and-project/index.md) · `/explore/algorithms/sketch-and-project/`

One canonical method; placements: linear-systems/random-projections. Implementations: none curated. Curated status: outline.

### Sketch-and-solve least squares (algorithm)

[algorithms/sketch-and-solve/index.md](../../content/algorithms/sketch-and-solve/index.md) · `/explore/algorithms/sketch-and-solve/`

One canonical method; placements: least-squares/sketched. Implementations: none curated. Curated status: outline.

### Stein doubling (algorithm)

[algorithms/stein-doubling/index.md](../../content/algorithms/stein-doubling/index.md) · `/explore/algorithms/stein-doubling/`

One canonical method; placements: linear-systems/matrix-equations. Implementations: none curated. Curated status: ready.

### Stochastic Lanczos quadrature (algorithm)

[algorithms/stochastic-lanczos-quadrature/index.md](../../content/algorithms/stochastic-lanczos-quadrature/index.md) · `/explore/algorithms/stochastic-lanczos-quadrature/`

One canonical method; placements: quadrature/stochastic, trace-estimation/spectral-functions. Implementations: none curated. Components: lanczos-quadrature. Curated status: ready.

### Subsampled randomized Hadamard transform (algorithm)

[algorithms/srht/index.md](../../content/algorithms/srht/index.md) · `/explore/algorithms/srht/`

One canonical method; placements: sketching/structured. Implementations: none curated. Curated status: outline.

### Two-space block Krylov (BCW) (algorithm)

[algorithms/rbki-sum/index.md](../../content/algorithms/rbki-sum/index.md) · `/explore/algorithms/rbki-sum/`

One canonical method; placements: low-rank-approximation/block-krylov. Implementations: batched, gaussian, truncated-batched, truncated-gaussian. Components: rbki. Curated status: ready.

### Accuracy and precision of Shah’s EIGH (analysis)

[algorithms/hermitian-spectral-bisection/analyses/shah-eigh.md](../../content/algorithms/hermitian-spectral-bisection/analyses/shah-eigh.md) · `/explore/algorithms/hermitian-spectral-bisection/analyses/shah-eigh/`

Mathematical analysis of hermitian-spectral-bisection with model-specific application links. Curated status: ready.

### Arnoldi basis and breakdown (analysis)

[algorithms/arnoldi/analyses/exact.md](../../content/algorithms/arnoldi/analyses/exact.md) · `/explore/algorithms/arnoldi/analyses/exact/`

Mathematical analysis of arnoldi with model-specific application links. Curated status: ready. 7 selected result groups.

### Block CG search spaces and orthogonality (analysis)

[algorithms/block-conjugate-gradient/analyses/exact.md](../../content/algorithms/block-conjugate-gradient/analyses/exact.md) · `/explore/algorithms/block-conjugate-gradient/analyses/exact/`

Mathematical analysis of block-conjugate-gradient with model-specific application links. Curated status: ready.

### Block Golub–Kahan relations (analysis)

[algorithms/golub-kahan/analyses/exact.md](../../content/algorithms/golub-kahan/analyses/exact.md) · `/explore/algorithms/golub-kahan/analyses/exact/`

Mathematical analysis of golub-kahan with model-specific application links. Curated status: ready. 4 selected result groups.

### Block Krylov error and block size (analysis)

[algorithms/rbki/analyses/bounds.md](../../content/algorithms/rbki/analyses/bounds.md) · `/explore/algorithms/rbki/analyses/bounds/`

Mathematical analysis of rbki with model-specific application links. Curated status: ready. 8 selected result groups.

### CGLS convergence (analysis)

[algorithms/cgls/analyses/exact.md](../../content/algorithms/cgls/analyses/exact.md) · `/explore/algorithms/cgls/analyses/exact/`

Mathematical analysis of cgls with model-specific application links. Curated status: ready. 1 selected result groups.

### CG–Lanczos correspondence (analysis)

[algorithms/conjugate-gradient/analyses/lanczos.md](../../content/algorithms/conjugate-gradient/analyses/lanczos.md) · `/explore/algorithms/conjugate-gradient/analyses/lanczos/`

Mathematical analysis of conjugate-gradient with model-specific application links. Curated status: ready.

### Cholesky existence and backward error (analysis)

[algorithms/cholesky/analyses/bounds.md](../../content/algorithms/cholesky/analyses/bounds.md) · `/explore/algorithms/cholesky/analyses/bounds/`

Mathematical analysis of cholesky with model-specific application links. Curated status: ready. 2 selected result groups.

### Closed form of the polar Newton iterates (analysis)

[algorithms/polar-newton/analyses/bounds.md](../../content/algorithms/polar-newton/analyses/bounds.md) · `/explore/algorithms/polar-newton/analyses/bounds/`

Mathematical analysis of polar-newton with model-specific application links. Curated status: ready. 1 selected result groups.

### CountSketch moments and embeddings (analysis)

[algorithms/countsketch/analyses/bounds.md](../../content/algorithms/countsketch/analyses/bounds.md) · `/explore/algorithms/countsketch/analyses/bounds/`

Mathematical analysis of countsketch with model-specific application links. Curated status: ready. 4 selected result groups.

### Deflation accuracy (analysis)

[algorithms/deflation/analyses/bounds.md](../../content/algorithms/deflation/analyses/bounds.md) · `/explore/algorithms/deflation/analyses/bounds/`

Mathematical analysis of deflation with model-specific application links. Curated status: ready. 2 selected result groups.

### Early truncation in generalized Nyström (analysis)

[algorithms/early-truncated-generalized-nystrom/analyses/bounds.md](../../content/algorithms/early-truncated-generalized-nystrom/analyses/bounds.md) · `/explore/algorithms/early-truncated-generalized-nystrom/analyses/bounds/`

Mathematical analysis of early-truncated-generalized-nystrom with model-specific application links. Curated status: ready. 1 selected result groups.

### Early truncation in randomized SVD (analysis)

[algorithms/early-truncated-rsvd/analyses/bounds.md](../../content/algorithms/early-truncated-rsvd/analyses/bounds.md) · `/explore/algorithms/early-truncated-rsvd/analyses/bounds/`

Mathematical analysis of early-truncated-rsvd with model-specific application links. Curated status: ready. 4 selected result groups.

### Error from the Stein residual (analysis)

[algorithms/stein-doubling/analyses/bounds.md](../../content/algorithms/stein-doubling/analyses/bounds.md) · `/explore/algorithms/stein-doubling/analyses/bounds/`

Mathematical analysis of stein-doubling with model-specific application links. Curated status: ready. 1 selected result groups.

### Error propagation under iterative sketching (analysis)

[algorithms/iterative-sketching/analyses/bounds.md](../../content/algorithms/iterative-sketching/analyses/bounds.md) · `/explore/algorithms/iterative-sketching/analyses/bounds/`

Mathematical analysis of iterative-sketching with model-specific application links. Curated status: ready. 1 selected result groups.

### Exact CG (analysis)

[algorithms/conjugate-gradient/analyses/exact.md](../../content/algorithms/conjugate-gradient/analyses/exact.md) · `/explore/algorithms/conjugate-gradient/analyses/exact/`

Mathematical analysis of conjugate-gradient with model-specific application links. Curated status: ready.

### Exact Hessenberg similarity (analysis)

[algorithms/hessenberg-reduction/analyses/exact.md](../../content/algorithms/hessenberg-reduction/analyses/exact.md) · `/explore/algorithms/hessenberg-reduction/analyses/exact/`

Mathematical analysis of hessenberg-reduction with model-specific application links. Curated status: ready. 1 selected result groups.

### Exact Lanczos (analysis)

[algorithms/lanczos/analyses/exact.md](../../content/algorithms/lanczos/analyses/exact.md) · `/explore/algorithms/lanczos/analyses/exact/`

Mathematical analysis of lanczos with model-specific application links. Curated status: ready.

### Exact Lanczos matrix functions (analysis)

[algorithms/lanczos-matrix-function/analyses/exact.md](../../content/algorithms/lanczos-matrix-function/analyses/exact.md) · `/explore/algorithms/lanczos-matrix-function/analyses/exact/`

Mathematical analysis of lanczos-matrix-function with model-specific application links. Curated status: ready.

### Exact Lanczos quadrature (analysis)

[algorithms/lanczos-quadrature/analyses/exact.md](../../content/algorithms/lanczos-quadrature/analyses/exact.md) · `/explore/algorithms/lanczos-quadrature/analyses/exact/`

Mathematical analysis of lanczos-quadrature with model-specific application links. Curated status: ready.

### Filtered range approximation (analysis)

[algorithms/filtered-randomized-svd/analyses/bounds.md](../../content/algorithms/filtered-randomized-svd/analyses/bounds.md) · `/explore/algorithms/filtered-randomized-svd/analyses/bounds/`

Mathematical analysis of filtered-randomized-svd with model-specific application links. Curated status: ready. 1 selected result groups.

### Frobenius error after truncating RSVD (analysis)

[algorithms/late-truncated-rsvd/analyses/bounds.md](../../content/algorithms/late-truncated-rsvd/analyses/bounds.md) · `/explore/algorithms/late-truncated-rsvd/analyses/bounds/`

Mathematical analysis of late-truncated-rsvd with model-specific application links. Curated status: ready.

### Full reorthogonalization (analysis)

[algorithms/lanczos/analyses/reorthogonalization.md](../../content/algorithms/lanczos/analyses/reorthogonalization.md) · `/explore/algorithms/lanczos/analyses/reorthogonalization/`

Mathematical analysis of lanczos with model-specific application links. Curated status: ready.

### GMRES optimality and convergence (analysis)

[algorithms/gmres/analyses/exact.md](../../content/algorithms/gmres/analyses/exact.md) · `/explore/algorithms/gmres/analyses/exact/`

Mathematical analysis of gmres with model-specific application links. Curated status: ready. 11 selected result groups.

### GMRES residual certificates and stopping tests (analysis)

[algorithms/gmres/analyses/residual-certificates.md](../../content/algorithms/gmres/analyses/residual-certificates.md) · `/explore/algorithms/gmres/analyses/residual-certificates/`

Mathematical analysis of gmres with model-specific application links. Curated status: ready. 6 selected result groups.

### Generalized Nyström approximation error (analysis)

[algorithms/generalized-nystrom/analyses/bounds.md](../../content/algorithms/generalized-nystrom/analyses/bounds.md) · `/explore/algorithms/generalized-nystrom/analyses/bounds/`

Mathematical analysis of generalized-nystrom with model-specific application links. Curated status: ready. 3 selected result groups.

### Hadamard sketch embeddings (analysis)

[algorithms/srht/analyses/bounds.md](../../content/algorithms/srht/analyses/bounds.md) · `/explore/algorithms/srht/analyses/bounds/`

Mathematical analysis of srht with model-specific application links. Curated status: ready. 6 selected result groups.

### Hessenberg QR by Givens rotations (analysis)

[algorithms/givens-hessenberg-qr/analyses/exact.md](../../content/algorithms/givens-hessenberg-qr/analyses/exact.md) · `/explore/algorithms/givens-hessenberg-qr/analyses/exact/`

Mathematical analysis of givens-hessenberg-qr with model-specific application links. Curated status: ready. 1 selected result groups.

### Householder reconstruction and triangularity (analysis)

[algorithms/householder-qr/analyses/exact.md](../../content/algorithms/householder-qr/analyses/exact.md) · `/explore/algorithms/householder-qr/analyses/exact/`

Mathematical analysis of householder-qr with model-specific application links. Curated status: ready.

### Hutch++ trace error (analysis)

[algorithms/hutchpp/analyses/bounds.md](../../content/algorithms/hutchpp/analyses/bounds.md) · `/explore/algorithms/hutchpp/analyses/bounds/`

Mathematical analysis of hutchpp with model-specific application links. Curated status: ready. 4 selected result groups.

### Iterative refinement under local errors (analysis)

[algorithms/iterative-refinement/analyses/bounds.md](../../content/algorithms/iterative-refinement/analyses/bounds.md) · `/explore/algorithms/iterative-refinement/analyses/bounds/`

Mathematical analysis of iterative-refinement with model-specific application links. Curated status: ready. 1 selected result groups.

### LDL existence and uniqueness (analysis)

[algorithms/ldl/analyses/exact.md](../../content/algorithms/ldl/analyses/exact.md) · `/explore/algorithms/ldl/analyses/exact/`

Mathematical analysis of ldl with model-specific application links. Curated status: ready.

### LU existence and row inclusion (analysis)

[algorithms/lu/analyses/exact.md](../../content/algorithms/lu/analyses/exact.md) · `/explore/algorithms/lu/analyses/exact/`

Mathematical analysis of lu with model-specific application links. Curated status: ready. 2 selected result groups.

### Landweber spectral filtering (analysis)

[algorithms/landweber-iteration/analyses/bounds.md](../../content/algorithms/landweber-iteration/analyses/bounds.md) · `/explore/algorithms/landweber-iteration/analyses/bounds/`

Mathematical analysis of landweber-iteration with model-specific application links. Curated status: ready. 1 selected result groups.

### Late truncation after Nyström block Krylov iteration (analysis)

[algorithms/late-truncated-nystrom-bki/analyses/bounds.md](../../content/algorithms/late-truncated-nystrom-bki/analyses/bounds.md) · `/explore/algorithms/late-truncated-nystrom-bki/analyses/bounds/`

Mathematical analysis of late-truncated-nystrom-bki with model-specific application links. Curated status: ready.

### Late truncation after Nyström subspace iteration (analysis)

[algorithms/late-truncated-nyssi/analyses/bounds.md](../../content/algorithms/late-truncated-nyssi/analyses/bounds.md) · `/explore/algorithms/late-truncated-nyssi/analyses/bounds/`

Mathematical analysis of late-truncated-nyssi with model-specific application links. Curated status: ready.

### Late truncation in generalized Nyström (analysis)

[algorithms/late-truncated-generalized-nystrom/analyses/bounds.md](../../content/algorithms/late-truncated-generalized-nystrom/analyses/bounds.md) · `/explore/algorithms/late-truncated-generalized-nystrom/analyses/bounds/`

Mathematical analysis of late-truncated-generalized-nystrom with model-specific application links. Curated status: ready. 2 selected result groups.

### MINRES residual polynomials (analysis)

[algorithms/minres/analyses/exact.md](../../content/algorithms/minres/analyses/exact.md) · `/explore/algorithms/minres/analyses/exact/`

Mathematical analysis of minres with model-specific application links. Curated status: ready. 11 selected result groups.

### Matrix functions from a perturbed Lanczos run (analysis)

[algorithms/lanczos-matrix-function/analyses/perturbed.md](../../content/algorithms/lanczos-matrix-function/analyses/perturbed.md) · `/explore/algorithms/lanczos-matrix-function/analyses/perturbed/`

Mathematical analysis of lanczos-matrix-function with model-specific application links. Curated status: ready.

### Minimax polar error (analysis)

[algorithms/polar-minimax-polynomial/analyses/bounds.md](../../content/algorithms/polar-minimax-polynomial/analyses/bounds.md) · `/explore/algorithms/polar-minimax-polynomial/analyses/bounds/`

Mathematical analysis of polar-minimax-polynomial with model-specific application links. Curated status: ready. 1 selected result groups.

### Newton iterates for the matrix sign (analysis)

[algorithms/matrix-sign-newton/analyses/bounds.md](../../content/algorithms/matrix-sign-newton/analyses/bounds.md) · `/explore/algorithms/matrix-sign-newton/analyses/bounds/`

Mathematical analysis of matrix-sign-newton with model-specific application links. Curated status: ready. 1 selected result groups.

### Newton–Schulz sign accuracy (analysis)

[algorithms/matrix-sign-newton-schulz/analyses/bounds.md](../../content/algorithms/matrix-sign-newton-schulz/analyses/bounds.md) · `/explore/algorithms/matrix-sign-newton-schulz/analyses/bounds/`

Mathematical analysis of matrix-sign-newton-schulz with model-specific application links. Curated status: ready. 8 selected result groups.

### Nyström block Krylov error (analysis)

[algorithms/nystrom-bki/analyses/bounds.md](../../content/algorithms/nystrom-bki/analyses/bounds.md) · `/explore/algorithms/nystrom-bki/analyses/bounds/`

Mathematical analysis of nystrom-bki with model-specific application links. Curated status: ready. 3 selected result groups.

### Nyström structure and random error (analysis)

[algorithms/nystrom/analyses/bounds.md](../../content/algorithms/nystrom/analyses/bounds.md) · `/explore/algorithms/nystrom/analyses/bounds/`

Mathematical analysis of nystrom with model-specific application links. Curated status: ready. 6 selected result groups.

### Nyström subspace iteration error (analysis)

[algorithms/nyssi/analyses/bounds.md](../../content/algorithms/nyssi/analyses/bounds.md) · `/explore/algorithms/nyssi/analyses/bounds/`

Mathematical analysis of nyssi with model-specific application links. Curated status: ready. 2 selected result groups.

### Orthogonality in Gram–Schmidt (analysis)

[algorithms/gram-schmidt/analyses/bounds.md](../../content/algorithms/gram-schmidt/analyses/bounds.md) · `/explore/algorithms/gram-schmidt/analyses/bounds/`

Mathematical analysis of gram-schmidt with model-specific application links. Curated status: ready. 3 selected result groups.

### Partial pivoting and element growth (analysis)

[algorithms/plu/analyses/bounds.md](../../content/algorithms/plu/analyses/bounds.md) · `/explore/algorithms/plu/analyses/bounds/`

Mathematical analysis of plu with model-specific application links. Curated status: ready. 3 selected result groups.

### Perturbed CG (analysis)

[algorithms/conjugate-gradient/analyses/perturbed.md](../../content/algorithms/conjugate-gradient/analyses/perturbed.md) · `/explore/algorithms/conjugate-gradient/analyses/perturbed/`

Mathematical analysis of conjugate-gradient with model-specific application links. Curated status: ready.

### Perturbed Lanczos (analysis)

[algorithms/lanczos/analyses/perturbed.md](../../content/algorithms/lanczos/analyses/perturbed.md) · `/explore/algorithms/lanczos/analyses/perturbed/`

Mathematical analysis of lanczos with model-specific application links. Curated status: ready.

### Pivoted Cholesky rank detection (analysis)

[algorithms/pivoted-cholesky/analyses/bounds.md](../../content/algorithms/pivoted-cholesky/analyses/bounds.md) · `/explore/algorithms/pivoted-cholesky/analyses/bounds/`

Mathematical analysis of pivoted-cholesky with model-specific application links. Curated status: ready. 1 selected result groups.

### Power iteration with fixed and random starts (analysis)

[algorithms/power-iteration/analyses/bounds.md](../../content/algorithms/power-iteration/analyses/bounds.md) · `/explore/algorithms/power-iteration/analyses/bounds/`

Mathematical analysis of power-iteration with model-specific application links. Curated status: ready. 2 selected result groups.

### Preconditioned CG optimality and convergence (analysis)

[algorithms/preconditioned-conjugate-gradient/analyses/exact.md](../../content/algorithms/preconditioned-conjugate-gradient/analyses/exact.md) · `/explore/algorithms/preconditioned-conjugate-gradient/analyses/exact/`

Mathematical analysis of preconditioned-conjugate-gradient with model-specific application links. Curated status: ready. 9 selected result groups.

### Preconditioned MINRES convergence (analysis)

[algorithms/preconditioned-minres/analyses/exact.md](../../content/algorithms/preconditioned-minres/analyses/exact.md) · `/explore/algorithms/preconditioned-minres/analyses/exact/`

Mathematical analysis of preconditioned-minres with model-specific application links. Curated status: ready. 7 selected result groups.

### Preconditioned Richardson convergence (analysis)

[algorithms/richardson-iteration/analyses/bounds.md](../../content/algorithms/richardson-iteration/analyses/bounds.md) · `/explore/algorithms/richardson-iteration/analyses/bounds/`

Mathematical analysis of richardson-iteration with model-specific application links. Curated status: ready. 1 selected result groups.

### QR and least squares (analysis)

[algorithms/qr/analyses/bounds.md](../../content/algorithms/qr/analyses/bounds.md) · `/explore/algorithms/qr/analyses/bounds/`

Mathematical analysis of qr with model-specific application links. Curated status: ready. 2 selected result groups.

### Quadrature from perturbed Lanczos runs (analysis)

[algorithms/lanczos-quadrature/analyses/perturbed.md](../../content/algorithms/lanczos-quadrature/analyses/perturbed.md) · `/explore/algorithms/lanczos-quadrature/analyses/perturbed/`

Mathematical analysis of lanczos-quadrature with model-specific application links. Curated status: ready.

### Random probes and spectral measures (analysis)

[algorithms/probe-spectral-estimation/analyses/bounds.md](../../content/algorithms/probe-spectral-estimation/analyses/bounds.md) · `/explore/algorithms/probe-spectral-estimation/analyses/bounds/`

Mathematical analysis of probe-spectral-estimation with model-specific application links. Curated status: ready. 3 selected result groups.

### Randomized Kaczmarz convergence (analysis)

[algorithms/randomized-kaczmarz/analyses/bounds.md](../../content/algorithms/randomized-kaczmarz/analyses/bounds.md) · `/explore/algorithms/randomized-kaczmarz/analyses/bounds/`

Mathematical analysis of randomized-kaczmarz with model-specific application links. Curated status: ready. 4 selected result groups.

### Randomized range-finder error (analysis)

[algorithms/randomized-svd/analyses/bounds.md](../../content/algorithms/randomized-svd/analyses/bounds.md) · `/explore/algorithms/randomized-svd/analyses/bounds/`

Mathematical analysis of randomized-svd with model-specific application links. Curated status: ready. 4 selected result groups.

### Randomized subspace iteration error (analysis)

[algorithms/rsi/analyses/bounds.md](../../content/algorithms/rsi/analyses/bounds.md) · `/explore/algorithms/rsi/analyses/bounds/`

Mathematical analysis of rsi with model-specific application links. Curated status: ready. 2 selected result groups.

### Reconstruction under row and column permutations (analysis)

[algorithms/pluq/analyses/exact.md](../../content/algorithms/pluq/analyses/exact.md) · `/explore/algorithms/pluq/analyses/exact/`

Mathematical analysis of pluq with model-specific application links. Curated status: ready.

### Ritz value approximation (analysis)

[algorithms/lanczos/analyses/ritz-values.md](../../content/algorithms/lanczos/analyses/ritz-values.md) · `/explore/algorithms/lanczos/analyses/ritz-values/`

Mathematical analysis of lanczos with model-specific application links. Curated status: ready. 1 selected result groups.

### Separation from the Schur grid (analysis)

[algorithms/complex-schur-spectral-subdivision/analyses/bounds.md](../../content/algorithms/complex-schur-spectral-subdivision/analyses/bounds.md) · `/explore/algorithms/complex-schur-spectral-subdivision/analyses/bounds/`

Mathematical analysis of complex-schur-spectral-subdivision with model-specific application links. Curated status: ready. 1 selected result groups.

### Shifted QR decoupling and Ritz values (analysis)

[algorithms/qr-iteration/analyses/bounds.md](../../content/algorithms/qr-iteration/analyses/bounds.md) · `/explore/algorithms/qr-iteration/analyses/bounds/`

Mathematical analysis of qr-iteration with model-specific application links. Curated status: ready. 3 selected result groups.

### Singular directions in Newton–Schulz polar iteration (analysis)

[algorithms/polar-newton-schulz/analyses/bounds.md](../../content/algorithms/polar-newton-schulz/analyses/bounds.md) · `/explore/algorithms/polar-newton-schulz/analyses/bounds/`

Mathematical analysis of polar-newton-schulz with model-specific application links. Curated status: ready. 1 selected result groups.

### Singular values and best low-rank approximation (analysis)

[algorithms/svd/analyses/bounds.md](../../content/algorithms/svd/analyses/bounds.md) · `/explore/algorithms/svd/analyses/bounds/`

Mathematical analysis of svd with model-specific application links. Curated status: ready. 4 selected result groups.

### Sketch preconditioning and least squares (analysis)

[algorithms/sketch-and-precondition/analyses/bounds.md](../../content/algorithms/sketch-and-precondition/analyses/bounds.md) · `/explore/algorithms/sketch-and-precondition/analyses/bounds/`

Mathematical analysis of sketch-and-precondition with model-specific application links. Curated status: ready. 4 selected result groups.

### Sketch-and-project iteration complexity (analysis)

[algorithms/sketch-and-project/analyses/bounds.md](../../content/algorithms/sketch-and-project/analyses/bounds.md) · `/explore/algorithms/sketch-and-project/analyses/bounds/`

Mathematical analysis of sketch-and-project with model-specific application links. Curated status: ready. 1 selected result groups.

### Sketched least-squares error (analysis)

[algorithms/sketch-and-solve/analyses/bounds.md](../../content/algorithms/sketch-and-solve/analyses/bounds.md) · `/explore/algorithms/sketch-and-solve/analyses/bounds/`

Mathematical analysis of sketch-and-solve with model-specific application links. Curated status: ready. 4 selected result groups.

### Spectral distance in the small eigenproblem (analysis)

[algorithms/inverse-iteration/analyses/bounds.md](../../content/algorithms/inverse-iteration/analyses/bounds.md) · `/explore/algorithms/inverse-iteration/analyses/bounds/`

Mathematical analysis of inverse-iteration with model-specific application links. Curated status: ready.

### Stochastic Lanczos quadrature error (analysis)

[algorithms/stochastic-lanczos-quadrature/analyses/trace-error.md](../../content/algorithms/stochastic-lanczos-quadrature/analyses/trace-error.md) · `/explore/algorithms/stochastic-lanczos-quadrature/analyses/trace-error/`

Mathematical analysis of stochastic-lanczos-quadrature with model-specific application links. Curated status: ready.

### The LSMR normal residual (analysis)

[algorithms/lsmr/analyses/exact.md](../../content/algorithms/lsmr/analyses/exact.md) · `/explore/algorithms/lsmr/analyses/exact/`

Mathematical analysis of lsmr with model-specific application links. Curated status: ready.

### The LSQR normal residual (analysis)

[algorithms/lsqr/analyses/exact.md](../../content/algorithms/lsqr/analyses/exact.md) · `/explore/algorithms/lsqr/analyses/exact/`

Mathematical analysis of lsqr with model-specific application links. Curated status: ready.

### The exact FOM projection (analysis)

[algorithms/fom/analyses/exact.md](../../content/algorithms/fom/analyses/exact.md) · `/explore/algorithms/fom/analyses/exact/`

Mathematical analysis of fom with model-specific application links. Curated status: ready.

### Trace estimator moments and tails (analysis)

[algorithms/girard-hutchinson/analyses/bounds.md](../../content/algorithms/girard-hutchinson/analyses/bounds.md) · `/explore/algorithms/girard-hutchinson/analyses/bounds/`

Mathematical analysis of girard-hutchinson with model-specific application links. Curated status: ready. 6 selected result groups.

### Truncated block Krylov error bounds (analysis)

[algorithms/late-truncated-rbki/analyses/bounds.md](../../content/algorithms/late-truncated-rbki/analyses/bounds.md) · `/explore/algorithms/late-truncated-rbki/analyses/bounds/`

Mathematical analysis of late-truncated-rbki with model-specific application links. Curated status: ready. 4 selected result groups.

### Truncated subspace iteration error bounds (analysis)

[algorithms/late-truncated-rsi/analyses/bounds.md](../../content/algorithms/late-truncated-rsi/analyses/bounds.md) · `/explore/algorithms/late-truncated-rsi/analyses/bounds/`

Mathematical analysis of late-truncated-rsi with model-specific application links. Curated status: ready.

### Two truncations and the lifted approximation (analysis)

[algorithms/early-and-late-truncated-rsvd/analyses/bounds.md](../../content/algorithms/early-and-late-truncated-rsvd/analyses/bounds.md) · `/explore/algorithms/early-and-late-truncated-rsvd/analyses/bounds/`

Mathematical analysis of early-and-late-truncated-rsvd with model-specific application links. Curated status: ready.

### Two-space Krylov bounds in Schatten norms (analysis)

[algorithms/rbki-sum/analyses/bounds.md](../../content/algorithms/rbki-sum/analyses/bounds.md) · `/explore/algorithms/rbki-sum/analyses/bounds/`

Mathematical analysis of rbki-sum with model-specific application links. Curated status: ready. 5 selected result groups.

### Block Krylov methods (family)

[families/block-krylov-methods.md](../../content/families/block-krylov-methods.md) · `/explore/families/block-krylov-methods/`

Shared conceptual reference. Task-local groups own placement and may select a subset of this family. Curated status: ready.

### Galerkin methods (family)

[families/galerkin-methods.md](../../content/families/galerkin-methods.md) · `/explore/families/galerkin-methods/`

Shared conceptual reference. Task-local groups own placement and may select a subset of this family. Curated status: ready.

### Generalized Nyström methods (family)

[families/generalized-nystrom-methods.md](../../content/families/generalized-nystrom-methods.md) · `/explore/families/generalized-nystrom-methods/`

Shared conceptual reference. Task-local groups own placement and may select a subset of this family. Curated status: ready.

### Matrix factorizations (family)

[families/matrix-factorizations.md](../../content/families/matrix-factorizations.md) · `/explore/families/matrix-factorizations/`

Shared conceptual reference. Task-local groups own placement and may select a subset of this family. Curated status: ready.

### Polar decomposition methods (family)

[families/polar-iterations.md](../../content/families/polar-iterations.md) · `/explore/families/polar-iterations/`

Shared conceptual reference. Task-local groups own placement and may select a subset of this family. Curated status: ready.

### RSVD-type methods (family)

[families/rsvd-type-methods.md](../../content/families/rsvd-type-methods.md) · `/explore/families/rsvd-type-methods/`

Shared conceptual reference. Task-local groups own placement and may select a subset of this family. Curated status: ready.

### Residual-minimization methods (family)

[families/residual-minimization-methods.md](../../content/families/residual-minimization-methods.md) · `/explore/families/residual-minimization-methods/`

Shared conceptual reference. Task-local groups own placement and may select a subset of this family. Curated status: ready.

### Subspace iteration methods (family)

[families/subspace-iteration-methods.md](../../content/families/subspace-iteration-methods.md) · `/explore/families/subspace-iteration-methods/`

Shared conceptual reference. Task-local groups own placement and may select a subset of this family. Curated status: ready.

### Explore numerical linear algebra (home)

[index.md](../../content/index.md) · `/`

Entry point or reference navigation. Curated status: ready.

### Arnoldi with retained matrix products (implementation)

[algorithms/arnoldi/implementations/ordinary.md](../../content/algorithms/arnoldi/implementations/ordinary.md) · `/explore/algorithms/arnoldi/implementations/ordinary/`

Execution page under arnoldi; preserves its parent method and arithmetic-specific scope. Primary models `exact` (blas-batched · additive bound · finite execution). Curated status: ready.

### BGS + Dense Schur (end-to-end) (implementation)

[algorithms/qr-iteration/implementations/dense-schur.md](../../content/algorithms/qr-iteration/implementations/dense-schur.md) · `/explore/algorithms/qr-iteration/implementations/dense-schur/`

Execution page under qr-iteration; preserves its parent method and arithmetic-specific scope. Primary models `bgs-iii-program` (custom contract · finite execution), `any-small-block` (custom contract). Curated status: ready.

### Block Golub–Kahan with a matrix oracle (implementation)

[algorithms/golub-kahan/implementations/batched.md](../../content/algorithms/golub-kahan/implementations/batched.md) · `/explore/algorithms/golub-kahan/implementations/batched/`

Execution page under golub-kahan; preserves its parent method and arithmetic-specific scope. Primary models `exact` (blas-batched-sampled · additive bound · finite execution). Curated status: ready.

### Block Golub–Kahan with full reorthogonalization (implementation)

[algorithms/golub-kahan/implementations/full-reorthogonalization.md](../../content/algorithms/golub-kahan/implementations/full-reorthogonalization.md) · `/explore/algorithms/golub-kahan/implementations/full-reorthogonalization/`

Execution page under golub-kahan; preserves its parent method and arithmetic-specific scope. Primary models `exact` (custom contract), `rounded` (custom contract). Curated status: ready. 5 selected result groups.

### Block Krylov Nyström in low-rank factors (implementation)

[algorithms/nystrom-bki/implementations/batched.md](../../content/algorithms/nystrom-bki/implementations/batched.md) · `/explore/algorithms/nystrom-bki/implementations/batched/`

Execution page under nystrom-bki; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Block Krylov Nyström with late truncation (implementation)

[algorithms/late-truncated-nystrom-bki/implementations/batched.md](../../content/algorithms/late-truncated-nystrom-bki/implementations/batched.md) · `/explore/algorithms/late-truncated-nystrom-bki/implementations/batched/`

Execution page under late-truncated-nystrom-bki; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Block Krylov Nyström with late truncation · Gaussian tape (implementation)

[algorithms/late-truncated-nystrom-bki/implementations/gaussian.md](../../content/algorithms/late-truncated-nystrom-bki/implementations/gaussian.md) · `/explore/algorithms/late-truncated-nystrom-bki/implementations/gaussian/`

Execution page under late-truncated-nystrom-bki; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Block Krylov Nyström · Gaussian tape (implementation)

[algorithms/nystrom-bki/implementations/gaussian.md](../../content/algorithms/nystrom-bki/implementations/gaussian.md) · `/explore/algorithms/nystrom-bki/implementations/gaussian/`

Execution page under nystrom-bki; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Block conjugate gradient (implementation)

[algorithms/block-conjugate-gradient/implementations/batched.md](../../content/algorithms/block-conjugate-gradient/implementations/batched.md) · `/explore/algorithms/block-conjugate-gradient/implementations/batched/`

Execution page under block-conjugate-gradient; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Blocked LU followed by square-root scaling (implementation)

[algorithms/cholesky/implementations/blocked.md](../../content/algorithms/cholesky/implementations/blocked.md) · `/explore/algorithms/cholesky/implementations/blocked/`

Execution page under cholesky; preserves its parent method and arithmetic-specific scope. Primary models `exact` (scalar-index-exact · finite execution). Curated status: ready.

### Blocked scalar elimination (implementation)

[algorithms/lu/implementations/blocked.md](../../content/algorithms/lu/implementations/blocked.md) · `/explore/algorithms/lu/implementations/blocked/`

Execution page under lu; preserves its parent method and arithmetic-specific scope. Primary models `exact` (scalar-index-exact · finite execution). Curated status: ready.

### Bottom-up reduction with stored accumulator (implementation)

[algorithms/hessenberg-reduction/implementations/with-accumulator.md](../../content/algorithms/hessenberg-reduction/implementations/with-accumulator.md) · `/explore/algorithms/hessenberg-reduction/implementations/with-accumulator/`

Execution page under hessenberg-reduction; preserves its parent method and arithmetic-specific scope. Primary models `standard` (routine contract). Curated status: ready.

### Bottom-up scalar reduction with rotation log (implementation)

[algorithms/hessenberg-reduction/implementations/bottom-up.md](../../content/algorithms/hessenberg-reduction/implementations/bottom-up.md) · `/explore/algorithms/hessenberg-reduction/implementations/bottom-up/`

Execution page under hessenberg-reduction; preserves its parent method and arithmetic-specific scope. Primary models `standard` (routine contract). Curated status: ready.

### CG with full reorthogonalization (implementation)

[algorithms/conjugate-gradient/implementations/full-reorthogonalization.md](../../content/algorithms/conjugate-gradient/implementations/full-reorthogonalization.md) · `/explore/algorithms/conjugate-gradient/implementations/full-reorthogonalization/`

Execution page under conjugate-gradient; preserves its parent method and arithmetic-specific scope. Primary models `exact` (routine contract). Curated status: ready.

### Capped Hermitian Newton–Schulz iteration (implementation)

[algorithms/matrix-sign-newton-schulz/implementations/capped.md](../../content/algorithms/matrix-sign-newton-schulz/implementations/capped.md) · `/explore/algorithms/matrix-sign-newton-schulz/implementations/capped/`

Execution page under matrix-sign-newton-schulz; preserves its parent method and arithmetic-specific scope. Primary models `word` (custom contract), `guarded` (custom contract · finite execution). Curated status: ready.

### Cholesky refinement in three precisions (implementation)

[algorithms/iterative-refinement/implementations/three-precision.md](../../content/algorithms/iterative-refinement/implementations/three-precision.md) · `/explore/algorithms/iterative-refinement/implementations/three-precision/`

Execution page under iterative-refinement; preserves its parent method and arithmetic-specific scope. Primary models `three-precisions` (custom contract). Curated status: ready.

### Classical Gram–Schmidt (CGS) (implementation)

[algorithms/gram-schmidt/implementations/classical.md](../../content/algorithms/gram-schmidt/implementations/classical.md) · `/explore/algorithms/gram-schmidt/implementations/classical/`

Execution page under gram-schmidt; preserves its parent method and arithmetic-specific scope. Primary models `relative` (routine contract), `standard` (routine contract). Curated status: ready.

### Colbrook’s randomized complex Schur solver (implementation)

[algorithms/complex-schur-spectral-subdivision/implementations/colbrook-schur.md](../../content/algorithms/complex-schur-spectral-subdivision/implementations/colbrook-schur.md) · `/explore/algorithms/complex-schur-spectral-subdivision/implementations/colbrook-schur/`

Execution page under complex-schur-spectral-subdivision; preserves its parent method and arithmetic-specific scope. Primary models `dense-ops` (custom contract · finite execution), `scalar-linked` (library primitives · finite execution). Curated status: ready. 3 selected result groups.

### Complete pivoting (implementation)

[algorithms/pluq/implementations/complete-pivoting.md](../../content/algorithms/pluq/implementations/complete-pivoting.md) · `/explore/algorithms/pluq/implementations/complete-pivoting/`

Execution page under pluq; preserves its parent method and arithmetic-specific scope. Primary models `exact` (scalar-index-exact · finite execution), `standard` (routine contract). Curated status: ready.

### Dense Schur with elementary disk sampling (implementation)

[algorithms/qr-iteration/implementations/dense-schur-elementary.md](../../content/algorithms/qr-iteration/implementations/dense-schur-elementary.md) · `/explore/algorithms/qr-iteration/implementations/dense-schur-elementary/`

Execution page under qr-iteration; preserves its parent method and arithmetic-specific scope. Primary models `elementary` (routine contract). Curated status: ready.

### Dense eigendecomposition with Schur vectors (implementation)

[algorithms/qr-iteration/implementations/dense-eigendecomposition.md](../../content/algorithms/qr-iteration/implementations/dense-eigendecomposition.md) · `/explore/algorithms/qr-iteration/implementations/dense-eigendecomposition/`

Execution page under qr-iteration; preserves its parent method and arithmetic-specific scope. Primary models `bgs-iii-program` (custom contract · finite execution). Curated status: ready.

### Dense eigendecomposition with elementary disk sampling (implementation)

[algorithms/qr-iteration/implementations/dense-eigendecomposition-elementary.md](../../content/algorithms/qr-iteration/implementations/dense-eigendecomposition-elementary.md) · `/explore/algorithms/qr-iteration/implementations/dense-eigendecomposition-elementary/`

Execution page under qr-iteration; preserves its parent method and arithmetic-specific scope. Primary models `elementary` (routine contract). Curated status: ready.

### Exact Hessenberg shifted QR (BGS I) (implementation)

[algorithms/qr-iteration/implementations/shifted-qr.md](../../content/algorithms/qr-iteration/implementations/shifted-qr.md) · `/explore/algorithms/qr-iteration/implementations/shifted-qr/`

Execution page under qr-iteration; preserves its parent method and arithmetic-specific scope. Primary models `exact` (custom contract · finite execution). Curated status: ready.

### FOM with an Arnoldi basis (implementation)

[algorithms/fom/implementations/basis.md](../../content/algorithms/fom/implementations/basis.md) · `/explore/algorithms/fom/implementations/basis/`

Execution page under fom; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Finite-precision Hessenberg shifted QR (BGS II) (implementation)

[algorithms/qr-iteration/implementations/rounded-shifted-qr.md](../../content/algorithms/qr-iteration/implementations/rounded-shifted-qr.md) · `/explore/algorithms/qr-iteration/implementations/rounded-shifted-qr/`

Execution page under qr-iteration; preserves its parent method and arithmetic-specific scope. Primary models `any-small-block` (custom contract), `bgs-iii-program` (custom contract · finite execution). Curated status: ready.

### First-maximum diagonal pivoting (implementation)

[algorithms/pivoted-cholesky/implementations/diagonal-pivoting.md](../../content/algorithms/pivoted-cholesky/implementations/diagonal-pivoting.md) · `/explore/algorithms/pivoted-cholesky/implementations/diagonal-pivoting/`

Execution page under pivoted-cholesky; preserves its parent method and arithmetic-specific scope. Primary models `exact` (scalar-index-exact · finite execution). Curated status: ready.

### Generalized Nyström in low-rank factors (implementation)

[algorithms/generalized-nystrom/implementations/batched.md](../../content/algorithms/generalized-nystrom/implementations/batched.md) · `/explore/algorithms/generalized-nystrom/implementations/batched/`

Execution page under generalized-nystrom; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Generalized Nyström with early truncation (implementation)

[algorithms/early-truncated-generalized-nystrom/implementations/batched.md](../../content/algorithms/early-truncated-generalized-nystrom/implementations/batched.md) · `/explore/algorithms/early-truncated-generalized-nystrom/implementations/batched/`

Execution page under early-truncated-generalized-nystrom; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Generalized Nyström with early truncation · Gaussian tape (implementation)

[algorithms/early-truncated-generalized-nystrom/implementations/gaussian.md](../../content/algorithms/early-truncated-generalized-nystrom/implementations/gaussian.md) · `/explore/algorithms/early-truncated-generalized-nystrom/implementations/gaussian/`

Execution page under early-truncated-generalized-nystrom; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Generalized Nyström with late truncation (implementation)

[algorithms/late-truncated-generalized-nystrom/implementations/batched.md](../../content/algorithms/late-truncated-generalized-nystrom/implementations/batched.md) · `/explore/algorithms/late-truncated-generalized-nystrom/implementations/batched/`

Execution page under late-truncated-generalized-nystrom; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Generalized Nyström with late truncation · Gaussian tape (implementation)

[algorithms/late-truncated-generalized-nystrom/implementations/gaussian.md](../../content/algorithms/late-truncated-generalized-nystrom/implementations/gaussian.md) · `/explore/algorithms/late-truncated-generalized-nystrom/implementations/gaussian/`

Execution page under late-truncated-generalized-nystrom; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Generalized Nyström · Gaussian tape (implementation)

[algorithms/generalized-nystrom/implementations/gaussian.md](../../content/algorithms/generalized-nystrom/implementations/gaussian.md) · `/explore/algorithms/generalized-nystrom/implementations/gaussian/`

Execution page under generalized-nystrom; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Hessenberg shifted QR with elementary disk sampling (implementation)

[algorithms/qr-iteration/implementations/rounded-shifted-qr-elementary.md](../../content/algorithms/qr-iteration/implementations/rounded-shifted-qr-elementary.md) · `/explore/algorithms/qr-iteration/implementations/rounded-shifted-qr-elementary/`

Execution page under qr-iteration; preserves its parent method and arithmetic-specific scope. Primary models `elementary` (routine contract). Curated status: ready.

### Hutch++ in two forward passes (implementation)

[algorithms/hutchpp/implementations/batched.md](../../content/algorithms/hutchpp/implementations/batched.md) · `/explore/algorithms/hutchpp/implementations/batched/`

Execution page under hutchpp; preserves its parent method and arithmetic-specific scope. Primary models `exact` (blas-batched-indexed · additive bound · finite execution). Curated status: ready.

### Hutch++ with exact operator products (implementation)

[algorithms/hutchpp/implementations/exact-linear.md](../../content/algorithms/hutchpp/implementations/exact-linear.md) · `/explore/algorithms/hutchpp/implementations/exact-linear/`

Execution page under hutchpp; preserves its parent method and arithmetic-specific scope. Primary models `exact-linear` (routine contract). Curated status: ready.

### LSMR with Golub–Kahan bidiagonalization (implementation)

[algorithms/lsmr/implementations/batched.md](../../content/algorithms/lsmr/implementations/batched.md) · `/explore/algorithms/lsmr/implementations/batched/`

Execution page under lsmr; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### LSQR with Golub–Kahan bidiagonalization (implementation)

[algorithms/lsqr/implementations/batched.md](../../content/algorithms/lsqr/implementations/batched.md) · `/explore/algorithms/lsqr/implementations/batched/`

Execution page under lsqr; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Lanczos with full reorthogonalization (implementation)

[algorithms/lanczos/implementations/full-reorthogonalization.md](../../content/algorithms/lanczos/implementations/full-reorthogonalization.md) · `/explore/algorithms/lanczos/implementations/full-reorthogonalization/`

Execution page under lanczos; preserves its parent method and arithmetic-specific scope. Primary models `exact` (routine contract), `standard` (routine contract), `stored-scalar` (rounded-real · finite execution). Curated status: ready. 9 selected result groups.

### Lanczos with selective reorthogonalization (implementation)

[algorithms/lanczos/implementations/selective-reorthogonalization.md](../../content/algorithms/lanczos/implementations/selective-reorthogonalization.md) · `/explore/algorithms/lanczos/implementations/selective-reorthogonalization/`

Execution page under lanczos; preserves its parent method and arithmetic-specific scope. Placeholder; does not establish program availability or correctness. Curated status: placeholder.

### MINRES iterate by full orthogonalization (implementation)

[algorithms/minres/implementations/full-orthogonalization.md](../../content/algorithms/minres/implementations/full-orthogonalization.md) · `/explore/algorithms/minres/implementations/full-orthogonalization/`

Execution page under minres; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### MINRES with a short recurrence (implementation)

[algorithms/minres/implementations/short-recurrence.md](../../content/algorithms/minres/implementations/short-recurrence.md) · `/explore/algorithms/minres/implementations/short-recurrence/`

Execution page under minres; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Modified Gram–Schmidt (MGS) (implementation)

[algorithms/gram-schmidt/implementations/modified.md](../../content/algorithms/gram-schmidt/implementations/modified.md) · `/explore/algorithms/gram-schmidt/implementations/modified/`

Execution page under gram-schmidt; preserves its parent method and arithmetic-specific scope. Primary models `exact` (routine contract), `scalar` (custom contract). Curated status: ready.

### Nyström in low-rank factors (implementation)

[algorithms/nystrom/implementations/batched.md](../../content/algorithms/nystrom/implementations/batched.md) · `/explore/algorithms/nystrom/implementations/batched/`

Execution page under nystrom; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Nyström subspace iteration in low-rank factors (implementation)

[algorithms/nyssi/implementations/batched.md](../../content/algorithms/nyssi/implementations/batched.md) · `/explore/algorithms/nyssi/implementations/batched/`

Execution page under nyssi; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Nyström subspace iteration with late truncation (implementation)

[algorithms/late-truncated-nyssi/implementations/batched.md](../../content/algorithms/late-truncated-nyssi/implementations/batched.md) · `/explore/algorithms/late-truncated-nyssi/implementations/batched/`

Execution page under late-truncated-nyssi; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Nyström subspace iteration with late truncation · Gaussian tape (implementation)

[algorithms/late-truncated-nyssi/implementations/gaussian.md](../../content/algorithms/late-truncated-nyssi/implementations/gaussian.md) · `/explore/algorithms/late-truncated-nyssi/implementations/gaussian/`

Execution page under late-truncated-nyssi; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Nyström subspace iteration · Gaussian tape (implementation)

[algorithms/nyssi/implementations/gaussian.md](../../content/algorithms/nyssi/implementations/gaussian.md) · `/explore/algorithms/nyssi/implementations/gaussian/`

Execution page under nyssi; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Nyström with late truncation (implementation)

[algorithms/nystrom/implementations/truncated-batched.md](../../content/algorithms/nystrom/implementations/truncated-batched.md) · `/explore/algorithms/nystrom/implementations/truncated-batched/`

Execution page under nystrom; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Nyström with late truncation · Gaussian tape (implementation)

[algorithms/nystrom/implementations/truncated-gaussian.md](../../content/algorithms/nystrom/implementations/truncated-gaussian.md) · `/explore/algorithms/nystrom/implementations/truncated-gaussian/`

Execution page under nystrom; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Nyström · Gaussian tape (implementation)

[algorithms/nystrom/implementations/gaussian.md](../../content/algorithms/nystrom/implementations/gaussian.md) · `/explore/algorithms/nystrom/implementations/gaussian/`

Execution page under nystrom; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Ordinary CG (implementation)

[algorithms/conjugate-gradient/implementations/ordinary.md](../../content/algorithms/conjugate-gradient/implementations/ordinary.md) · `/explore/algorithms/conjugate-gradient/implementations/ordinary/`

Execution page under conjugate-gradient; preserves its parent method and arithmetic-specific scope. Primary models `exact` (routine contract), `relative` (routine contract), `stored-scalar` (rounded-real · finite execution). Curated status: ready.

### Ordinary Lanczos (implementation)

[algorithms/lanczos/implementations/ordinary.md](../../content/algorithms/lanczos/implementations/ordinary.md) · `/explore/algorithms/lanczos/implementations/ordinary/`

Execution page under lanczos; preserves its parent method and arithmetic-specific scope. Primary models `exact` (routine contract), `oracle-blas` (routine contract), `oracle-arithmetic` (routine contract), `stored-scalar` (rounded-real · finite execution). Curated status: ready.

### Partial pivoting (implementation)

[algorithms/plu/implementations/standard.md](../../content/algorithms/plu/implementations/standard.md) · `/explore/algorithms/plu/implementations/standard/`

Execution page under plu; preserves its parent method and arithmetic-specific scope. Primary models `exact` (scalar-index-exact · finite execution), `standard` (routine contract). Curated status: ready.

### Randomized SVD in low-rank factors (implementation)

[algorithms/randomized-svd/implementations/ordinary.md](../../content/algorithms/randomized-svd/implementations/ordinary.md) · `/explore/algorithms/randomized-svd/implementations/ordinary/`

Execution page under randomized-svd; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Randomized SVD with early truncation (implementation)

[algorithms/early-truncated-rsvd/implementations/standard.md](../../content/algorithms/early-truncated-rsvd/implementations/standard.md) · `/explore/algorithms/early-truncated-rsvd/implementations/standard/`

Execution page under early-truncated-rsvd; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Randomized SVD with early truncation · Gaussian tape (implementation)

[algorithms/early-truncated-rsvd/implementations/gaussian.md](../../content/algorithms/early-truncated-rsvd/implementations/gaussian.md) · `/explore/algorithms/early-truncated-rsvd/implementations/gaussian/`

Execution page under early-truncated-rsvd; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Randomized SVD with late truncation (implementation)

[algorithms/late-truncated-rsvd/implementations/standard.md](../../content/algorithms/late-truncated-rsvd/implementations/standard.md) · `/explore/algorithms/late-truncated-rsvd/implementations/standard/`

Execution page under late-truncated-rsvd; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Randomized SVD with late truncation · Gaussian tape (implementation)

[algorithms/late-truncated-rsvd/implementations/gaussian.md](../../content/algorithms/late-truncated-rsvd/implementations/gaussian.md) · `/explore/algorithms/late-truncated-rsvd/implementations/gaussian/`

Execution page under late-truncated-rsvd; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Randomized SVD with two rank caps (implementation)

[algorithms/early-and-late-truncated-rsvd/implementations/standard.md](../../content/algorithms/early-and-late-truncated-rsvd/implementations/standard.md) · `/explore/algorithms/early-and-late-truncated-rsvd/implementations/standard/`

Execution page under early-and-late-truncated-rsvd; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Randomized SVD with two rank caps · Gaussian tape (implementation)

[algorithms/early-and-late-truncated-rsvd/implementations/gaussian.md](../../content/algorithms/early-and-late-truncated-rsvd/implementations/gaussian.md) · `/explore/algorithms/early-and-late-truncated-rsvd/implementations/gaussian/`

Execution page under early-and-late-truncated-rsvd; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Randomized SVD · Gaussian tape (implementation)

[algorithms/randomized-svd/implementations/gaussian.md](../../content/algorithms/randomized-svd/implementations/gaussian.md) · `/explore/algorithms/randomized-svd/implementations/gaussian/`

Execution page under randomized-svd; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Randomized block Krylov in low-rank factors (implementation)

[algorithms/rbki/implementations/batched.md](../../content/algorithms/rbki/implementations/batched.md) · `/explore/algorithms/rbki/implementations/batched/`

Execution page under rbki; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Randomized block Krylov with late truncation (implementation)

[algorithms/late-truncated-rbki/implementations/batched.md](../../content/algorithms/late-truncated-rbki/implementations/batched.md) · `/explore/algorithms/late-truncated-rbki/implementations/batched/`

Execution page under late-truncated-rbki; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Randomized block Krylov with late truncation · Gaussian tape (implementation)

[algorithms/late-truncated-rbki/implementations/gaussian.md](../../content/algorithms/late-truncated-rbki/implementations/gaussian.md) · `/explore/algorithms/late-truncated-rbki/implementations/gaussian/`

Execution page under late-truncated-rbki; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Randomized block Krylov · Gaussian tape (implementation)

[algorithms/rbki/implementations/gaussian.md](../../content/algorithms/rbki/implementations/gaussian.md) · `/explore/algorithms/rbki/implementations/gaussian/`

Execution page under rbki; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Randomized shifted inverse iteration (BGS III) (implementation)

[algorithms/inverse-iteration/implementations/small-eig.md](../../content/algorithms/inverse-iteration/implementations/small-eig.md) · `/explore/algorithms/inverse-iteration/implementations/small-eig/`

Execution page under inverse-iteration; preserves its parent method and arithmetic-specific scope. Primary models `standard` (custom contract · finite execution). Curated status: ready. 3 selected result groups.

### Residual, solve and update as operations (implementation)

[algorithms/iterative-refinement/implementations/three-operations.md](../../content/algorithms/iterative-refinement/implementations/three-operations.md) · `/explore/algorithms/iterative-refinement/implementations/three-operations/`

Execution page under iterative-refinement; preserves its parent method and arithmetic-specific scope. Primary models `operation-accuracies` (custom contract). Curated status: ready.

### Right-looking scalar factorization (implementation)

[algorithms/cholesky/implementations/right-looking.md](../../content/algorithms/cholesky/implementations/right-looking.md) · `/explore/algorithms/cholesky/implementations/right-looking/`

Execution page under cholesky; preserves its parent method and arithmetic-specific scope. Primary models `exact` (scalar-index-exact · finite execution), `standard` (routine contract), `finite-range` (custom contract). Curated status: ready.

### Rook pivoting (implementation)

[algorithms/pluq/implementations/rook-pivoting.md](../../content/algorithms/pluq/implementations/rook-pivoting.md) · `/explore/algorithms/pluq/implementations/rook-pivoting/`

Execution page under pluq; preserves its parent method and arithmetic-specific scope. Primary models `exact` (scalar-index-exact · finite execution), `standard` (routine contract). Curated status: ready.

### Sampled QR subspace extraction (implementation)

[algorithms/deflation/implementations/sampled-qr.md](../../content/algorithms/deflation/implementations/sampled-qr.md) · `/explore/algorithms/deflation/implementations/sampled-qr/`

Execution page under deflation; preserves its parent method and arithmetic-specific scope. Primary models `word` (custom contract), `gaussian` (custom contract · finite execution). Curated status: ready.

### Scalar LU followed by diagonal extraction (implementation)

[algorithms/ldl/implementations/standard.md](../../content/algorithms/ldl/implementations/standard.md) · `/explore/algorithms/ldl/implementations/standard/`

Execution page under ldl; preserves its parent method and arithmetic-specific scope. Primary models `exact` (scalar-index-exact · finite execution). Curated status: ready.

### Scaled partial pivoting (implementation)

[algorithms/plu/implementations/scaled.md](../../content/algorithms/plu/implementations/scaled.md) · `/explore/algorithms/plu/implementations/scaled/`

Execution page under plu; preserves its parent method and arithmetic-specific scope. Primary models `exact` (scalar-index-exact · finite execution). Curated status: ready.

### Shah’s EIGH with a supplied radius (implementation)

[algorithms/hermitian-spectral-bisection/implementations/shah-eigh.md](../../content/algorithms/hermitian-spectral-bisection/implementations/shah-eigh.md) · `/explore/algorithms/hermitian-spectral-bisection/implementations/shah-eigh/`

Execution page under hermitian-spectral-bisection; preserves its parent method and arithmetic-specific scope. Primary models `float-machine` (custom contract · finite execution), `classical-dense` (library primitives · finite execution). Curated status: ready.

### Shah’s EIGH with automatic scaling (implementation)

[algorithms/hermitian-spectral-bisection/implementations/shah-eigh-automatic-scaling.md](../../content/algorithms/hermitian-spectral-bisection/implementations/shah-eigh-automatic-scaling.md) · `/explore/algorithms/hermitian-spectral-bisection/implementations/shah-eigh-automatic-scaling/`

Execution page under hermitian-spectral-bisection; preserves its parent method and arithmetic-specific scope. Primary models `classical-dense` (library primitives), `supplied-kernels` (custom contract). Curated status: ready.

### SmallEig with elementary disk sampling (implementation)

[algorithms/inverse-iteration/implementations/small-eig-elementary.md](../../content/algorithms/inverse-iteration/implementations/small-eig-elementary.md) · `/explore/algorithms/inverse-iteration/implementations/small-eig-elementary/`

Execution page under inverse-iteration; preserves its parent method and arithmetic-specific scope. Primary models `elementary` (routine contract). Curated status: ready.

### Standard PCG recurrence (implementation)

[algorithms/preconditioned-conjugate-gradient/implementations/standard.md](../../content/algorithms/preconditioned-conjugate-gradient/implementations/standard.md) · `/explore/algorithms/preconditioned-conjugate-gradient/implementations/standard/`

Execution page under preconditioned-conjugate-gradient; preserves its parent method and arithmetic-specific scope. Primary models `exact` (routine contract). Curated status: ready. 9 selected result groups.

### Stored adjacent-row rotation kernel (implementation)

[algorithms/givens-hessenberg-qr/implementations/row-rotation.md](../../content/algorithms/givens-hessenberg-qr/implementations/row-rotation.md) · `/explore/algorithms/givens-hessenberg-qr/implementations/row-rotation/`

Execution page under givens-hessenberg-qr; preserves its parent method and arithmetic-specific scope. Primary models `exact` (routine contract). Curated status: ready.

### Stored scalar PCG from zero (implementation)

[algorithms/preconditioned-conjugate-gradient/implementations/stored-rounded-zero-start.md](../../content/algorithms/preconditioned-conjugate-gradient/implementations/stored-rounded-zero-start.md) · `/explore/algorithms/preconditioned-conjugate-gradient/implementations/stored-rounded-zero-start/`

Execution page under preconditioned-conjugate-gradient; preserves its parent method and arithmetic-specific scope. Primary models `standard` (rounded-real · finite execution). Curated status: ready.

### Streaming Girard–Hutchinson with a matrix oracle (implementation)

[algorithms/girard-hutchinson/implementations/batched.md](../../content/algorithms/girard-hutchinson/implementations/batched.md) · `/explore/algorithms/girard-hutchinson/implementations/batched/`

Execution page under girard-hutchinson; preserves its parent method and arithmetic-specific scope. Primary models `exact` (blas-batched-sampled · additive bound · finite execution). Curated status: ready.

### Subspace iteration in low-rank factors (implementation)

[algorithms/rsi/implementations/batched.md](../../content/algorithms/rsi/implementations/batched.md) · `/explore/algorithms/rsi/implementations/batched/`

Execution page under rsi; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Subspace iteration with late truncation (implementation)

[algorithms/late-truncated-rsi/implementations/batched.md](../../content/algorithms/late-truncated-rsi/implementations/batched.md) · `/explore/algorithms/late-truncated-rsi/implementations/batched/`

Execution page under late-truncated-rsi; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Subspace iteration with late truncation · Gaussian tape (implementation)

[algorithms/late-truncated-rsi/implementations/gaussian.md](../../content/algorithms/late-truncated-rsi/implementations/gaussian.md) · `/explore/algorithms/late-truncated-rsi/implementations/gaussian/`

Execution page under late-truncated-rsi; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Subspace iteration · Gaussian tape (implementation)

[algorithms/rsi/implementations/gaussian.md](../../content/algorithms/rsi/implementations/gaussian.md) · `/explore/algorithms/rsi/implementations/gaussian/`

Execution page under rsi; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Threshold pivoting (implementation)

[algorithms/plu/implementations/threshold.md](../../content/algorithms/plu/implementations/threshold.md) · `/explore/algorithms/plu/implementations/threshold/`

Execution page under plu; preserves its parent method and arithmetic-specific scope. Primary models `exact` (scalar-index-exact · finite execution). Curated status: ready.

### Two-pass classical Gram–Schmidt basis extension (implementation)

[algorithms/gram-schmidt/implementations/two-pass-basis-extension.md](../../content/algorithms/gram-schmidt/implementations/two-pass-basis-extension.md) · `/explore/algorithms/gram-schmidt/implementations/two-pass-basis-extension/`

Execution page under gram-schmidt; preserves its parent method and arithmetic-specific scope. Primary models `exact` (routine contract), `standard` (routine contract). Curated status: ready. 4 selected result groups.

### Two-space block Krylov in low-rank factors (implementation)

[algorithms/rbki-sum/implementations/batched.md](../../content/algorithms/rbki-sum/implementations/batched.md) · `/explore/algorithms/rbki-sum/implementations/batched/`

Execution page under rbki-sum; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Two-space block Krylov with late truncation (implementation)

[algorithms/rbki-sum/implementations/truncated-batched.md](../../content/algorithms/rbki-sum/implementations/truncated-batched.md) · `/explore/algorithms/rbki-sum/implementations/truncated-batched/`

Execution page under rbki-sum; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### Two-space block Krylov with late truncation · Gaussian tape (implementation)

[algorithms/rbki-sum/implementations/truncated-gaussian.md](../../content/algorithms/rbki-sum/implementations/truncated-gaussian.md) · `/explore/algorithms/rbki-sum/implementations/truncated-gaussian/`

Execution page under rbki-sum; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Two-space block Krylov · Gaussian tape (implementation)

[algorithms/rbki-sum/implementations/gaussian.md](../../content/algorithms/rbki-sum/implementations/gaussian.md) · `/explore/algorithms/rbki-sum/implementations/gaussian/`

Execution page under rbki-sum; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched-sampled · additive bound · finite execution). Curated status: ready.

### Unpivoted elimination (implementation)

[algorithms/lu/implementations/standard.md](../../content/algorithms/lu/implementations/standard.md) · `/explore/algorithms/lu/implementations/standard/`

Execution page under lu; preserves its parent method and arithmetic-specific scope. Primary models `exact` (scalar-index-exact · finite execution). Curated status: ready.

### Zero-guarded semidefinite factorization (implementation)

[algorithms/cholesky/implementations/semidefinite.md](../../content/algorithms/cholesky/implementations/semidefinite.md) · `/explore/algorithms/cholesky/implementations/semidefinite/`

Execution page under cholesky; preserves its parent method and arithmetic-specific scope. Primary models `exact` (scalar-index-exact · finite execution). Curated status: ready.

### Zero-start GMRES with retained images (implementation)

[algorithms/gmres/implementations/batched.md](../../content/algorithms/gmres/implementations/batched.md) · `/explore/algorithms/gmres/implementations/batched/`

Execution page under gmres; preserves its parent method and arithmetic-specific scope. Primary models `exact` (dense-spectral-batched · additive bound · finite execution). Curated status: ready.

### API reference (index)

[api-reference.md](../../content/api-reference.md) · `/explore/api-reference/`

Entry point or reference navigation. Curated status: ready.

### Algorithms (index)

[algorithms.md](../../content/algorithms.md) · `/explore/algorithms/`

Entry point or reference navigation. Curated status: ready.

### Computational tasks (index)

[tasks.md](../../content/tasks.md) · `/explore/tasks/`

Entry point or reference navigation. Curated status: ready.

### Explorer map (index)

[map.md](../../content/map.md) · `/explore/map/`

Entry point or reference navigation. Curated status: ready.

### Lean reference (index)

[library.md](../../content/library.md) · `/explore/library/`

Entry point or reference navigation. Curated status: ready.

### Operation models (index)

[operation-models.md](../../content/operation-models.md) · `/explore/operation-models/`

Entry point or reference navigation. Curated status: ready.

### Search the explorer (index)

[search.md](../../content/search.md) · `/explore/search/`

Entry point or reference navigation. Curated status: ready.

### Software (index)

[software.md](../../content/software.md) · `/explore/software/`

Entry point or reference navigation. Curated status: ready.

### Theory (index)

[theory.md](../../content/theory.md) · `/explore/theory/`

Entry point or reference navigation. Curated status: ready.

### Where to find algorithm guarantees (index)

[coverage.md](../../content/coverage.md) · `/explore/coverage/`

Entry point or reference navigation. Curated status: ready.

### Eigenvalues (task)

[tasks/eigenvalues.md](../../content/tasks/eigenvalues.md) · `/explore/tasks/eigenvalues/`

Task-specific groups: Spectral divide-and-conquer; Krylov factorizations; Power and subspace iteration; QR eigenvalue methods; Jacobi methods; Eigensolver building blocks. Curated status: ready.

### Krylov factorizations (task)

[tasks/krylov-factorizations.md](../../content/tasks/krylov-factorizations.md) · `/explore/tasks/krylov-factorizations/`

Task-specific groups: Arnoldi, Lanczos, and Golub–Kahan. Curated status: ready.

### Least squares (task)

[tasks/least-squares.md](../../content/tasks/least-squares.md) · `/explore/tasks/least-squares/`

Task-specific groups: Krylov least-squares methods; Sketch-based solvers; Factorization-based solvers; Gradient and row-action methods. Curated status: ready.

### Linear systems (task)

[tasks/linear-systems.md](../../content/tasks/linear-systems.md) · `/explore/tasks/linear-systems/`

Task-specific groups: Galerkin methods; Residual minimization; Direct factorization methods; Iterative refinement; Matrix equations; Stationary iterations; Randomized projection methods. Curated status: ready.

### Low-rank approximation (task)

[tasks/low-rank-approximation.md](../../content/tasks/low-rank-approximation.md) · `/explore/tasks/low-rank-approximation/`

Task-specific groups: RSVD-type methods; Subspace iteration methods; Block Krylov methods; Nyström methods for PSD matrices; Generalized Nyström (GN); Singular-value truncation. Curated status: ready. 5 selected result groups.

### Matrix factorizations and bases (task)

[tasks/matrix-factorizations.md](../../content/tasks/matrix-factorizations.md) · `/explore/tasks/matrix-factorizations/`

Task-specific groups: Dense triangular factorizations; Orthogonal factors and bases; Singular-value decompositions; Polar decomposition methods. Curated status: ready.

### Matrix functions (task)

[tasks/matrix-functions.md](../../content/tasks/matrix-functions.md) · `/explore/tasks/matrix-functions/`

Task-specific groups: Krylov approximation of matrix-function actions; Matrix iterations; Shared Krylov constructions. Curated status: ready.

### Quadrature and quadratic forms (task)

[tasks/quadrature.md](../../content/tasks/quadrature.md) · `/explore/tasks/quadrature/`

Task-specific groups: Lanczos quadrature; Stochastic quadrature; Shared recurrence. Curated status: ready.

### Sketching and embeddings (task)

[tasks/sketching.md](../../content/tasks/sketching.md) · `/explore/tasks/sketching/`

Task-specific groups: Sparse embeddings; Structured orthogonal embeddings. Curated status: ready.

### Trace estimation and spectral statistics (task)

[tasks/trace-estimation.md](../../content/tasks/trace-estimation.md) · `/explore/tasks/trace-estimation/`

Task-specific groups: Random-probe estimators; Low-rank variance reduction; Spectral-function traces; Shared Krylov construction. Curated status: ready.

### Best-rank approximation and truncation (theory)

[theory/best-rank-approximation.md](../../content/theory/best-rank-approximation.md) · `/explore/theory/best-rank-approximation/`

Reusable theory; parents: matrix-analysis. Scoped source selectors checked against this extraction. Curated status: outline. 6 selected result groups.

### Chebyshev polynomials (theory)

[theory/chebyshev-polynomials.md](../../content/theory/chebyshev-polynomials.md) · `/explore/theory/chebyshev-polynomials/`

Reusable theory; parents: polynomial-approximation. Scoped source selectors checked against this extraction. Curated status: outline. 5 selected result groups.

### Computational models (theory)

[theory/computational-models.md](../../content/theory/computational-models.md) · `/explore/theory/computational-models/`

Reusable theory; subject hub. Navigation or authored exposition; no directory-wide theorem import. Curated status: outline.

### Concentration inequalities (theory)

[theory/concentration.md](../../content/theory/concentration.md) · `/explore/theory/concentration/`

Reusable theory; parents: probability. Scoped source selectors checked against this extraction. Curated status: outline. 20 selected result groups.

### Distributions, moments, and random probes (theory)

[theory/probability-distributions.md](../../content/theory/probability-distributions.md) · `/explore/theory/probability-distributions/`

Reusable theory; parents: probability. Scoped source selectors checked against this extraction. Curated status: outline. 18 selected result groups.

### Embeddings and sketch guarantees (theory)

[theory/sketching-theory.md](../../content/theory/sketching-theory.md) · `/explore/theory/sketching-theory/`

Reusable theory; parents: probability, matrix-analysis. Scoped source selectors checked against this extraction. Curated status: outline. 39 selected result groups.

### Factorization identities and existence (theory)

[theory/matrix-factorization-theory.md](../../content/theory/matrix-factorization-theory.md) · `/explore/theory/matrix-factorization-theory/`

Reusable theory; parents: matrix-analysis. Scoped source selectors checked against this extraction. Curated status: outline. 23 selected result groups.

### Finite-precision Krylov analysis (theory)

[theory/finite-precision-krylov.md](../../content/theory/finite-precision-krylov.md) · `/explore/theory/finite-precision-krylov/`

Reusable theory; parents: finite-precision, krylov-spaces. Scoped source selectors checked against this extraction. Curated status: outline. 41 selected result groups.

### Krylov spaces (theory)

[theory/krylov-spaces.md](../../content/theory/krylov-spaces.md) · `/explore/theory/krylov-spaces/`

Reusable theory; parents: matrix-analysis, polynomial-approximation. Scoped source selectors checked against this extraction. Curated status: outline. 2 selected result groups.

### Matrix analysis (theory)

[theory/matrix-analysis.md](../../content/theory/matrix-analysis.md) · `/explore/theory/matrix-analysis/`

Reusable theory; subject hub. Navigation or authored exposition; no directory-wide theorem import. Curated status: outline.

### Matrix equations and stability (theory)

[theory/matrix-equations.md](../../content/theory/matrix-equations.md) · `/explore/theory/matrix-equations/`

Reusable theory; parents: spectral-theory. Scoped source selectors checked against this extraction. Curated status: outline. 15 selected result groups.

### Matrix functions and operator inequalities (theory)

[theory/matrix-functions.md](../../content/theory/matrix-functions.md) · `/explore/theory/matrix-functions/`

Reusable theory; parents: matrix-analysis. Scoped source selectors checked against this extraction. Curated status: outline. 56 selected result groups.

### Matrix inequalities and majorization (theory)

[theory/matrix-inequalities.md](../../content/theory/matrix-inequalities.md) · `/explore/theory/matrix-inequalities/`

Reusable theory; parents: matrix-analysis. Scoped source selectors checked against this extraction. Curated status: outline. 30 selected result groups.

### Matrix norms (theory)

[theory/matrix-norms.md](../../content/theory/matrix-norms.md) · `/explore/theory/matrix-norms/`

Reusable theory; parents: matrix-analysis. Scoped source selectors checked against this extraction. Curated status: outline. 10 selected result groups.

### Matrix polynomials and functional calculus (theory)

[theory/matrix-polynomials.md](../../content/theory/matrix-polynomials.md) · `/explore/theory/matrix-polynomials/`

Reusable theory; parents: matrix-analysis, polynomial-approximation. Scoped source selectors checked against this extraction. Curated status: outline. 3 selected result groups.

### Measurability of randomized constructions (theory)

[theory/measurability.md](../../content/theory/measurability.md) · `/explore/theory/measurability/`

Reusable theory; parents: probability. Scoped source selectors checked against this extraction. Curated status: outline. 1 selected result groups.

### Minimax approximation (theory)

[theory/minimax-approximation.md](../../content/theory/minimax-approximation.md) · `/explore/theory/minimax-approximation/`

Reusable theory; parents: polynomial-approximation. Scoped source selectors checked against this extraction. Curated status: outline. 6 selected result groups.

### Oracle and query lower bounds (theory)

[theory/complexity-lower-bounds.md](../../content/theory/complexity-lower-bounds.md) · `/explore/theory/complexity-lower-bounds/`

Reusable theory; parents: computational-models. Scoped source selectors checked against this extraction. Curated status: outline. 14 selected result groups.

### Orthogonal polynomials and quadrature (theory)

[theory/orthogonal-polynomials.md](../../content/theory/orthogonal-polynomials.md) · `/explore/theory/orthogonal-polynomials/`

Reusable theory; parents: polynomial-approximation. Scoped source selectors checked against this extraction. Curated status: outline. 14 selected result groups.

### Perturbation theory (theory)

[theory/perturbation-theory.md](../../content/theory/perturbation-theory.md) · `/explore/theory/perturbation-theory/`

Reusable theory; parents: matrix-analysis. Scoped source selectors checked against this extraction. Curated status: outline. 24 selected result groups.

### Polynomial approximation (theory)

[theory/polynomial-approximation.md](../../content/theory/polynomial-approximation.md) · `/explore/theory/polynomial-approximation/`

Reusable theory; subject hub. Navigation or authored exposition; no directory-wide theorem import. Curated status: outline.

### Polynomial approximation and interpolation bounds (theory)

[theory/polynomial-error-bounds.md](../../content/theory/polynomial-error-bounds.md) · `/explore/theory/polynomial-error-bounds/`

Reusable theory; parents: polynomial-approximation. Scoped source selectors checked against this extraction. Curated status: outline. 20 selected result groups.

### Probability for numerical linear algebra (theory)

[theory/probability.md](../../content/theory/probability.md) · `/explore/theory/probability/`

Reusable theory; subject hub. Navigation or authored exposition; no directory-wide theorem import. Curated status: outline.

### Projection principles for linear systems (theory)

[theory/projection-methods.md](../../content/theory/projection-methods.md) · `/explore/theory/projection-methods/`

Reusable theory; parents: krylov-spaces, subspaces. Scoped source selectors checked against this extraction. Curated status: outline. 2 selected result groups.

### Pseudoinverses (theory)

[theory/pseudoinverses.md](../../content/theory/pseudoinverses.md) · `/explore/theory/pseudoinverses/`

Reusable theory; parents: matrix-analysis. Scoped source selectors checked against this extraction. Curated status: outline. 15 selected result groups.

### Pseudospectral shattering and Gaussian regularization (theory)

[theory/pseudospectral-shattering.md](../../content/theory/pseudospectral-shattering.md) · `/explore/theory/pseudospectral-shattering/`

Reusable theory; parents: random-matrices, perturbation-theory. Scoped source selectors checked against this extraction. Curated status: outline.

### Random matrices and sketch laws (theory)

[theory/random-matrices.md](../../content/theory/random-matrices.md) · `/explore/theory/random-matrices/`

Reusable theory; parents: probability. Scoped source selectors checked against this extraction. Curated status: outline. 24 selected result groups.

### Rank, determinants, and Schur complements (theory)

[theory/matrix-algebra.md](../../content/theory/matrix-algebra.md) · `/explore/theory/matrix-algebra/`

Reusable theory; parents: matrix-analysis. Scoped source selectors checked against this extraction. Curated status: outline. 13 selected result groups.

### Rounding and finite-precision arithmetic (theory)

[theory/finite-precision.md](../../content/theory/finite-precision.md) · `/explore/theory/finite-precision/`

Reusable theory; parents: computational-models, matrix-analysis. Scoped source selectors checked against this extraction. Curated status: outline. 8 selected result groups.

### Sampling maps and ideal-tape couplings (theory)

[theory/random-sampling-models.md](../../content/theory/random-sampling-models.md) · `/explore/theory/random-sampling-models/`

Reusable theory; parents: finite-precision, probability-distributions. Navigation or authored exposition; no directory-wide theorem import. Curated status: ready.

### Singular values (theory)

[theory/singular-values.md](../../content/theory/singular-values.md) · `/explore/theory/singular-values/`

Reusable theory; parents: matrix-analysis. Scoped source selectors checked against this extraction. Curated status: outline. 8 selected result groups.

### Spectral structure and matrix pencils (theory)

[theory/spectral-structure.md](../../content/theory/spectral-structure.md) · `/explore/theory/spectral-structure/`

Reusable theory; parents: spectral-theory. Scoped source selectors checked against this extraction. Curated status: outline. 21 selected result groups.

### Spectral theory (theory)

[theory/spectral-theory.md](../../content/theory/spectral-theory.md) · `/explore/theory/spectral-theory/`

Reusable theory; parents: matrix-analysis. Scoped source selectors checked against this extraction. Curated status: outline. 15 selected result groups.

### Structural theory for randomized low-rank approximation (theory)

[theory/randomized-low-rank-theory.md](../../content/theory/randomized-low-rank-theory.md) · `/explore/theory/randomized-low-rank-theory/`

Reusable theory; parents: best-rank-approximation, random-matrices. Scoped source selectors checked against this extraction. Curated status: outline. 14 selected result groups.

### Structured matrices (theory)

[theory/structured-matrices.md](../../content/theory/structured-matrices.md) · `/explore/theory/structured-matrices/`

Reusable theory; parents: matrix-analysis. Scoped source selectors checked against this extraction. Curated status: outline. 8 selected result groups.

### Subspaces and projectors (theory)

[theory/subspaces.md](../../content/theory/subspaces.md) · `/explore/theory/subspaces/`

Reusable theory; parents: matrix-analysis. Scoped source selectors checked against this extraction. Curated status: outline. 7 selected result groups.

## Remaining content work

Implementation outlines or placeholders remaining in this snapshot — 1.

- lanczos/selective-reorthogonalization

Implementation headlines describe the program, model, resource evidence and numerical hypotheses for each offered variant.

### Results still reached only through Library

None.
