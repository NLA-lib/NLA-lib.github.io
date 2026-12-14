# Algorithm implementation coverage

Library snapshot `91c1d204e4` contains 19,512 exported declarations. Of 70 Explorer algorithms, 39 have a ready implementation and 31 do not. Of those gaps, 24 have at least one linked result in the export.

A gap means the catalog has no ready implementation page with its required certificate available. A result can be a bound, an existence theorem or a component. Check its scope before choosing a routine. A blank result count means the catalog supplies no matching result ID.

| Algorithm | Result groups | Example Lean declaration |
| --- | ---: | --- |
| [arnoldi](../../content/algorithms/arnoldi/index.md) | 6 | `NLAlib.IsGradedKrylovBasis.eq_arnoldiMatrix` |
| [block-conjugate-gradient](../../content/algorithms/block-conjugate-gradient/index.md) | — | — |
| [cgls](../../content/algorithms/cgls/index.md) | 1 | `NLAlib.re_quadForm_sub_cgIterate_conjTranspose_mul_le_four_mul_pow` |
| [countsketch](../../content/algorithms/countsketch/index.md) | 4 | `NLAlib.HasOrthonormalCols.integral_frobNorm_conjTranspose_mul_self_sub_one_sq_of_hasLaw_countSketch` |
| [filtered-randomized-svd](../../content/algorithms/filtered-randomized-svd/index.md) | 1 | `NLAlib.HasOrthonormalCols.frobNorm_sub_rsvd_cfc_sq_le` |
| [fom](../../content/algorithms/fom/index.md) | — | — |
| [gmres](../../content/algorithms/gmres/index.md) | 9 | `NLAlib.isMinOn_gmresIterate` |
| [householder-qr](../../content/algorithms/householder-qr/index.md) | — | — |
| [iterative-sketching](../../content/algorithms/iterative-sketching/index.md) | 1 | `NLAlib.IsSubspaceEmbedding.norm_mulVec_sub_iterativeSketching_sq_le` |
| [jacobi-eigenvalue](../../content/algorithms/jacobi-eigenvalue/index.md) | — | — |
| [lanczos-matrix-function](../../content/algorithms/lanczos-matrix-function/index.md) | 9 | `Matrix.IsHermitian.lanczosFA_eq_cfc_mulVec_of_krylovGrade_le` |
| [lanczos-quadrature](../../content/algorithms/lanczos-quadrature/index.md) | 1 | `Matrix.IsHermitian.lanczosQuadrature_eq_gaussQuadrature` |
| [landweber-iteration](../../content/algorithms/landweber-iteration/index.md) | 1 | `NLAlib.IsSVD.one_sub_smul_conjTranspose_mul_self_pow` |
| [lsqr](../../content/algorithms/lsqr/index.md) | — | — |
| [matrix-sign-newton](../../content/algorithms/matrix-sign-newton/index.md) | 1 | `NLAlib.IsMatrixSign.signNewtonIterate_eq` |
| [minres](../../content/algorithms/minres/index.md) | 11 | `Matrix.IsHermitian.norm_sub_mulVec_gmresIterate_le_two_mul_pow` |
| [polar-minimax-polynomial](../../content/algorithms/polar-minimax-polynomial/index.md) | 1 | `NLAlib.IsGreedyOddMinimax.specNorm_polarFactor_sub_oddMatrixIterate_le` |
| [polar-newton](../../content/algorithms/polar-newton/index.md) | 1 | `NLAlib.IsSVD.polarNewtonIterate_eq` |
| [polar-newton-schulz](../../content/algorithms/polar-newton-schulz/index.md) | 1 | `NLAlib.IsSVD.polarSchulzIterate_eq` |
| [power-iteration](../../content/algorithms/power-iteration/index.md) | 2 | `Matrix.IsHermitian.abs_sub_rayleighQuotient_pow_mulVec_le` |
| [preconditioned-minres](../../content/algorithms/preconditioned-minres/index.md) | 7 | `Matrix.PosDef.isMinOn_pminresIterate` |
| [probe-spectral-estimation](../../content/algorithms/probe-spectral-estimation/index.md) | 3 | `NLAlib.integral_integral_probeSpectralMeasure` |
| [qr](../../content/algorithms/qr/index.md) | 2 | `NLAlib.isQR_givensHessenberg` |
| [randomized-kaczmarz](../../content/algorithms/randomized-kaczmarz/index.md) | 3 | `NLAlib.exists_forall_integral_norm_sub_kaczmarzIterate_sq_le_of_hasLaw_iidSequence_of_mul_log_le` |
| [richardson-iteration](../../content/algorithms/richardson-iteration/index.md) | 1 | `Matrix.PosDef.re_quadForm_sub_richardsonIterate_le` |
| [sketch-and-precondition](../../content/algorithms/sketch-and-precondition/index.md) | 4 | `NLAlib.IsSubspaceEmbedding.pseudoConditionNumber_mul_sq_le` |
| [sketch-and-project](../../content/algorithms/sketch-and-project/index.md) | 1 | `NLAlib.exists_forall_integral_norm_sub_sketchAndProjectIterate_sq_le_of_hasLaw_iidSequence_of_log_div_le` |
| [sketch-and-solve](../../content/algorithms/sketch-and-solve/index.md) | — | — |
| [srht](../../content/algorithms/srht/index.md) | 6 | `NLAlib.measureReal_exists_leverageScore_mul_diagonal_gt_le_of_hasLaw_rademacherVector` |
| [stochastic-lanczos-quadrature](../../content/algorithms/stochastic-lanczos-quadrature/index.md) | — | — |
| [svd](../../content/algorithms/svd/index.md) | 4 | `NLAlib.exists_isSVD` |

## Reproduction

Run `python3 audit_routines.py path/to/explore-data.json` from the Explorer directory. The optional `--inventory FILE` writes the names of definitions whose signatures mention `Routine`, `ProgramR` or `Solver` for manual review. Helpers and specializations can appear in that list, and type aliases can obscure other definitions. The page counts use authored metadata.
