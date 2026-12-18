# Operation models for Explorer routines

The review at NLAlib `86d94c40` covers 91 ready implementation pages with
114 arithmetic-model choices. The branch includes library main `0e96c121`
and Explorer main `629a509`. Of these choices, 45 use the dense spectral
oracle signature checked below, 24 explicitly declare a custom contract and
the remaining 45 include registered certificates, scalar call checks and
contract specializations. These counts describe different types of evidence.

## Batched signature checks

The library catalog entry `dense-spectral-oracles` is the local kernel family
`Ops.RealKernels.denseSpectral`. The access model
`Ops.RealKernels.denseSpectralOracle` adds `BatchedOperatorOp` for a hidden
matrix. The distinction matters even if local SVD is the most expensive step.

* 26 choices use `DenseSpectralOracleOp` directly. They cover 19 supplied-sketch
  routines and seven solver implementations. Full-storage MINRES uses GMRES.
* 19 Gaussian variants add `SampleOp` through `LowRank.Gaussian.Operation`.
  They require a law on the tape and charge for draws and storage.
* The Explorer checks the routine type and the composition of the operation
  family from the export. The program theorems still supply the interpretation,
  local prices, oracle counts and numerical guarantees. A matching signature
  alone never earns a whole-program certificate.

## Custom choices to review first

| Implementation | Evidence and next decision |
| --- | --- |
| Arnoldi with retained images | The Lean routine is generic over scalar, BLAS1 and batched access. It can use a narrower set of operations than GMRES. Bind a concrete specialization before treating it as a fixed dense spectral routine. |
| Girard–Hutchinson and Hutch++ | Both use the shared batch primitive. The former adds its own local operations and the latter adds index, BLAS and sampling operations. A common sampled interface should preserve the streaming and two-batch schedules. |
| Block Golub–Kahan | The batched program combines `OrthOp`, sampling and batched access. The full-reorthogonalization driver uses a forward/adjoint pair and an extension contract. Both need an explicit justification for the extension cost and result. |
| Shah supplied kernels, both radius policies | The supplied complex kernel contracts have separate numerical assumptions. Both scalar choices already have standard-model call checks. |

## Certified models

The Explorer marks a result **Library model** when its compiled Lean algorithm certificate uses the registered model for the cited routine. A more general theorem can specialize to a library contract without certifying the entire program and its costs. The second table identifies those cases separately.

| Implementation and choice | Registered profile | Evidence |
| --- | --- | --- |
| LU, standard and blocked. LDL, standard | Real scalar arithmetic with indices, exact | The LU, blocked LU and LDL certification algorithms instantiate `ScalarIndex.model`. The machine is exact. |
| Cholesky, blocked, right-looking and semidefinite. Pivoted Cholesky, diagonal pivoting | Real scalar arithmetic with indices, exact | Each factorization has its own exact algorithm certificate. |
| PLU, partial, scaled and threshold pivoting. PLUQ, complete and rook pivoting | Real scalar arithmetic with indices, exact | Each certificate executes the pivot selection and factorization under the scalar/index contracts. |
| Ordinary CG, ordinary Lanczos and full-reorthogonalization Lanczos, stored-scalar choices | Real scalar arithmetic, adversarial relative | The counted scalar certificates use `RoundedScalarBlas.model`. Matrix products and vector updates are linked to scalar routines. |
| Stored rounded zero-start PCG | Real scalar arithmetic, adversarial relative | The stored PCG certificate uses `RoundedScalarBlas.model` for both matrix applications and for the vector operations. |

These are 16 certified assignments. On the pivoting pages the real model applies to the factorization result. The separate native-launch results also require unsigned index widths, representability, typed buffers and successful bounded execution. A finite execution theorem about an implementation does not change the primitive model of the abstract factorization proof.

## Contract specializations and compositions

| Implementation and choice | Usable model and remaining hypotheses |
| --- | --- |
| Right-looking Cholesky, standard | Relative real scalar arithmetic. The pivot margins and success conditions remain in the theorem. |
| PLU partial, PLUQ complete and rook, standard | Relative real scalar arithmetic with indices. The routine requires exact natural literals through its input-dependent bound. |
| Givens Hessenberg QR, row rotation | Exact real scalar arithmetic for the row update with supplied coefficients. This page certifies one update. |
| Hessenberg reduction, bottom-up and with accumulator | Relative real scalar arithmetic with indices supplies the scalar and index contracts. Both analyses need bounded exact literals. The accumulator version also tracks replay and the reduction’s numerical invariant. |
| Classical Gram–Schmidt, relative and standard | The first theorem accepts supplied BLAS error coefficients. The sequential and pairwise library contracts give particular coefficients. The linked standard implementation executes scalar arithmetic and has schedule-specific reduction bounds. |
| Modified Gram–Schmidt, exact | Exact Level 1 BLAS supplies the real specialization. The theorem also permits complex words and Hermitian dot products. |
| Two-pass basis extension, exact and standard | Exact Level 1 BLAS realizes the zero-threshold real theorem. The rounded theorem can use sequential relative BLAS subject to its pass, dimension and orthogonality budgets. |
| Ordinary CG, exact and relative | Level 1 BLAS and one matvec oracle. The relative CG theorem accepts caller-supplied allowances. |
| PCG, standard implementation, exact choice | Exact Level 1 BLAS and two exact matvec actions. The matrix and preconditioner have distinct contracts and call counts. |
| Ordinary Lanczos, oracle BLAS and oracle arithmetic | BLAS and a normwise matvec oracle in the first choice. In the second, vector operations reduce to scalar arithmetic while matvec remains an oracle. |
| Full-reorthogonalization Lanczos, exact and standard | Level 1 BLAS and a matvec oracle. The rounded theorem also constrains basis extension at each step. |
| Stored Hutch++ | The real specialization uses the registered stored-matvec profile with supplied primitive prices. The full Lean certificate permits complex storage and Hermitian products. Its Gaussian tape law belongs to the probability theorem. |
| BGS SmallEig, shifted QR, dense Schur and dense eigendecomposition with elementary sampling | The full linked Ops bodies pass the relative elementary-arithmetic, index and tape signature check. Each polar sample reduces to two uniform reads and seven scalar operations. The local perturbation and disk-avoidance theorems account for rounding. The whole-solver probability proof remains open for these programs. |
| Colbrook Schur, scalar-linked | The existing linked-program check restricts the scalar operations. The implementation also uses index queries and explicit tape reads. The supplied-kernel choice is described below. |

The Lean fixture checks the scalar and BLAS specializations for Givens rotation, right-looking Cholesky, partial/complete/rook pivoting, real modified Gram–Schmidt and exact two-pass extension. These checks establish routine contracts. The individual result supplies its termination, accuracy and resource hypotheses. [Lean contract checks](../../tests/routine_model_contracts.lean)

## Choices outside the catalog

| Implementation and choice | What prevents a full assignment |
| --- | --- |
| Right-looking Cholesky, finite range | Its guarded arithmetic admits additive underflow error and can fail on a range violation. |
| Modified Gram–Schmidt, scalar | Even over real inputs the linked program contains a conjugation opcode. For complex inputs conjugation also changes the value. |
| Colbrook Schur, supplied kernels. Sampled QR deflation, word and Gaussian choices | Packed-complex matrix kernels, supplied prices and tape reads. Colbrook uses a triangular solve. Deflation uses full QR and multiplication. Its probabilistic guarantee additionally requires a Gaussian tape law. The catalog dense factorization tier gives exact real kernel identities. |
| Golub–Kahan, exact and rounded | The registered forward and adjoint oracle supplies both actions of one matrix, with separate prices. Both schedules use a basis-extension contract. The rounded choice also needs its extension error parameters. |
| Capped Newton–Schulz, word and guarded | The word model supplies a matrix product on stored entries. The guarded Hermitian analysis adds range and product-error assumptions. |
| Iterative refinement, three operations and three precisions | One implementation assumes error laws for a residual, a correction solve and an update. The other uses distinct precisions in the numerical phases. A triangular-solve primitive or one scalar roundoff parameter cannot express these guarantees. |
| SmallEig inverse iteration. BGS III choices in dense Schur, dense eigendecomposition and rounded shifted QR | The fixed SmallEig model includes an exact polar-disk sampler with a unit call price, alongside scalar arithmetic, indices and tape reads. Separate elementary-function implementations compute the sample from two uniform words. Their sampler execution, local rounding and disk avoidance bounds are proved. The original whole-solver probability bounds still apply to the exact-sampler programs. |
| Dense Schur and rounded shifted QR, supplied small-block solver | The leaf is a program parameter. Its body, work, termination and numerical guarantees must be supplied. Classify a concrete leaf substitution separately. |
| Shifted QR, exact deflation | The solver calls priced Ritz and local eigenvalue kernels with specific guarantees. Exact symmetric eigendecomposition and thin SVD do not provide those contracts. |

## Exact batched access

The [coverage report](routine-coverage.md) tracks current algorithm pages. Stored and rounded choices retain their own contracts.

A batch fixes all of its columns before receiving a response. The width counts products and a request counts one pass. A vector call is a width-one request. For PCG, `IndexedOracle` separates the system and applied inverse preconditioner. For Golub–Kahan, forward and adjoint requests refer to the same matrix. The cost tables separate local arithmetic from oracle work.

| Family | Execution evidence |
| --- | --- |
| CG, PCG and Lanczos | Width-one wrappers reuse the vector routines. Query bounds use the iteration cap. |
| Block Golub–Kahan | Each round submits a forward block and an adjoint block. |
| Arnoldi | Modified Gram–Schmidt builds the basis and retains each image. The projection identity recovers the Hessenberg matrix. |
| GMRES and full-storage MINRES | The zero-start solver applies the pseudoinverse of the retained images locally. The MINRES equivalence requires an invertible symmetric matrix. The cost is for full storage. |
| Generalized Nyström, randomized SVD and randomized block Krylov | Each Gaussian routine draws its starting blocks from the tape and calls the supplied-sketch routine. The two versions have identical query, pass and local arithmetic bounds. The Gaussian version also charges draws and scratch space for the blocks. |
| Hutch++ and Girard–Hutchinson | Hutch++ submits two dependent batches. The streaming estimator submits one probe at a time. |

## Remaining Krylov work

Block CG, FOM, short-recurrence MINRES, LSQR and LSMR have fixed-step routines with query, arithmetic and workspace proofs. All five have exact output proofs. FOM returns the Galerkin iterate, short MINRES returns the Paige–Saunders iterate, and the other three return their respective block or bidiagonal recurrence solutions. Selective reorthogonalization still needs execution evidence. Ritz value bounds for a supplied subspace leave the computation of the projected eigenpairs to be implemented.

## Catalog decisions to consider

1. The four BGS elementary implementations share one linked disk routine. The next numerical obligation is to propagate its inflated exclusion radius and norm bound through the adaptive shifts, leaf calls and final probability budget.
2. A real/complex distinction for BLAS and dense kernels would serve MGS, Hutch++ and complex Schur routines. Complex storage must admit a representation by two real components, with complex calls reducible to operations of the selected real scalar arithmetic model. A rounded dense variant would need its own per-kernel guarantees, including the triangular solve.
3. Keep single and paired operator actions composable. Golub–Kahan uses the registered adjoint pair. PCG already illustrates two independent actions.
4. Revisit bounded-exponent and multiple-precision models independently. Cholesky demonstrates a need for range and underflow semantics. Iterative refinement demonstrates a need to choose precision by phase.
