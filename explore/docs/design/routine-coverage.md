# Algorithm implementation coverage

Library snapshot `20aee2c111` contains 20,597 exported declarations. Of 72 Explorer algorithms, 46 have a ready implementation and 26 do not. Of those gaps, 23 have at least one linked result in the export.

A gap means the catalog has no ready implementation page with its required certificate available. A result can be a bound, an existence theorem or a component. Check its scope before choosing a routine. Counts use distinct result IDs selected or quoted on the algorithm and its own analyses. A blank result count means the catalog supplies no matching result ID.

| Algorithm | Result groups | Example Lean declaration |
| --- | ---: | --- |
| [cgls](../../content/algorithms/cgls/index.md) | 1 | `NLAlib.re_quadForm_sub_cgIterate_conjTranspose_mul_le_four_mul_pow` |
| [countsketch](../../content/algorithms/countsketch/index.md) | 4 | `NLAlib.integral_frobNorm_conjTranspose_mul_sub_sq_of_hasLaw_countSketch` |
| [filtered-randomized-svd](../../content/algorithms/filtered-randomized-svd/index.md) | 1 | `NLAlib.SymmetricGauge.integral_matrixNorm_conjTranspose_mul_self_sub_rsvd_aeval_le_of_hasLaw_gaussianMatrix` |
| [householder-qr](../../content/algorithms/householder-qr/index.md) | — | — |
| [iterative-sketching](../../content/algorithms/iterative-sketching/index.md) | 1 | `NLAlib.IsSubspaceEmbedding.norm_mulVec_sub_iterativeSketching_sq_le` |
| [jacobi-eigenvalue](../../content/algorithms/jacobi-eigenvalue/index.md) | — | — |
| [lanczos-matrix-function](../../content/algorithms/lanczos-matrix-function/index.md) | 13 | `Matrix.IsHermitian.compressedCfc_inv_eq_galerkinInverse` |
| [lanczos-quadrature](../../content/algorithms/lanczos-quadrature/index.md) | 3 | `Matrix.IsHermitian.lanczosQuadrature_succ_eq_sum` |
| [landweber-iteration](../../content/algorithms/landweber-iteration/index.md) | 1 | `NLAlib.IsSVD.richardsonIterate_smul_conjTranspose_zero` |
| [matrix-sign-newton](../../content/algorithms/matrix-sign-newton/index.md) | 1 | `NLAlib.IsMatrixSign.signNewtonIterate_eq` |
| [polar-minimax-polynomial](../../content/algorithms/polar-minimax-polynomial/index.md) | 1 | `NLAlib.IsSVD.oddMatrixIterate_eq` |
| [polar-newton](../../content/algorithms/polar-newton/index.md) | 1 | `NLAlib.IsSVD.polarNewtonIterate_eq` |
| [polar-newton-schulz](../../content/algorithms/polar-newton-schulz/index.md) | 1 | `NLAlib.columnGramDefect_polarSchulzStep` |
| [power-iteration](../../content/algorithms/power-iteration/index.md) | 2 | `Matrix.IsHermitian.abs_sub_rayleighQuotient_pow_mulVec_le` |
| [preconditioned-minres](../../content/algorithms/preconditioned-minres/index.md) | 7 | `Matrix.IsHermitian.re_quadForm_sub_mulVec_pminresIterate_le_four_mul_pow` |
| [probe-spectral-estimation](../../content/algorithms/probe-spectral-estimation/index.md) | 3 | `NLAlib.integral_integral_probeSpectralMeasure` |
| [qr](../../content/algorithms/qr/index.md) | 2 | `NLAlib.isQR_givensHessenberg` |
| [randomized-kaczmarz](../../content/algorithms/randomized-kaczmarz/index.md) | 4 | `NLAlib.integral_norm_sub_pinv_mulVec_extendedKaczmarzIterate_fst_sq_le_of_hasLaw_iidSequence` |
| [richardson-iteration](../../content/algorithms/richardson-iteration/index.md) | 1 | `Matrix.PosDef.re_quadForm_sub_richardsonIterate_le` |
| [sketch-and-precondition](../../content/algorithms/sketch-and-precondition/index.md) | 4 | `NLAlib.IsSubspaceEmbedding.pseudoConditionNumber_mul_sq_le` |
| [sketch-and-project](../../content/algorithms/sketch-and-project/index.md) | 1 | `NLAlib.integral_norm_sub_sketchAndProjectIterate_sq_le_of_hasLaw_iidSequence` |
| [sketch-and-solve](../../content/algorithms/sketch-and-solve/index.md) | — | — |
| [srht](../../content/algorithms/srht/index.md) | 6 | `NLAlib.measureReal_specNorm_conjTranspose_mul_sub_ge_le_of_hasLaw_srht` |
| [stein-doubling](../../content/algorithms/stein-doubling/index.md) | 1 | `NLAlib.steinDoubling_eq` |
| [stochastic-lanczos-quadrature](../../content/algorithms/stochastic-lanczos-quadrature/index.md) | 2 | `Matrix.IsHermitian.norm_trace_cfc_sub_slq_le_of_isUniformApproxOn` |
| [svd](../../content/algorithms/svd/index.md) | 4 | `NLAlib.sum_Ico_singularValues_sq_le_frobNorm_sub_sq_of_rank_le` |

## Reproduction

Run `python3 audit_routines.py path/to/explore-data.json` from the Explorer directory. The optional `--inventory FILE` writes the names of definitions whose signatures mention `Routine`, `ProgramR` or `Solver` for manual review. Helpers and specializations can appear in that list, and type aliases can obscure other definitions. The page counts use authored metadata.
