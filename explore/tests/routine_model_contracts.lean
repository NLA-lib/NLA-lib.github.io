import NLAlib.Krylov.Orthogonalization.CGS2.ExtendExact
import NLAlib.Ops.Logic.RCLikeBlasReal
import NLAlib.Matrix.Factorizations.LU.RoundedPartial
import NLAlib.Matrix.Factorizations.LU.RoundedComplete
import NLAlib.Matrix.Factorizations.LU.RoundedRook
import NLAlib.Matrix.Factorizations.Cholesky.Relative
import NLAlib.Matrix.FinitePrecision.GivensPrograms
import NLAlib.Matrix.Factorizations.MGS.Routine
import NLAlib.Ops.Profiles.ExactBlas
import NLAlib.Ops.Profiles.ScalarIndex
import NLAlib.Ops.Profiles.RoundedScalarBlas

/-! Check specializations of generic routine theorems cited in the Explorer model audit. -/
open NLAlib NLAlib.Ops
variable {r b : ℕ} {P : Problem ℝ r b} {d : Fin r → ℕ} {x : P.Input d}
variable {M : Machine ℝ} {u : ℝ} {bound : ℕ}

section Pivoting
variable {I : Interp ScalarIndex.Operation ScalarIndex.Queries ℝ}
variable (h : (ScalarIndex.model P M id).contracts d x I)
variable (rounded : StdModel u id M) (hu : 0 ≤ u) (lit : IsExactNatLit id M bound)
example : LU.factorPartial.Meets I (LU.Rounded.factorRowPivotedSpec id u 1 bound) := by
  obtain ⟨hs, hi, hc, hq⟩ := ScalarIndex.laws h
  exact LU.Rounded.factorPartial_meets hs hc hi hq rounded hu lit

example : LU.factorComplete.Meets I (LU.Rounded.factorPivotedSpec id u 1 false bound) := by
  obtain ⟨hs, hi, hc, hq⟩ := ScalarIndex.laws h
  exact LU.Rounded.factorComplete_meets hs hc hi (ScalarIndex.isIndexCopy h) hq rounded hu lit

example : LU.factorRook.Meets I (LU.Rounded.factorPivotedSpec id u 1 false bound) := by
  obtain ⟨hs, hi, hc, hq⟩ := ScalarIndex.laws h
  exact LU.Rounded.factorRook_meets hs hc hi (ScalarIndex.isIndexCopy h) hq rounded hu lit
end Pivoting

section Scalars
variable {I : Interp ScalarOp CmpTst ℝ}
example (h : (RoundedScalarBlas.model P exactMachine).contracts d x I) :
    rotateRowsRoutine.Meets I (rotateRowsSpec exactMachine) :=
  rotateRowsRoutine_meets (RoundedScalarBlas.model_laws h).1

example (h : (RoundedScalarBlas.model P M).contracts d x I) (rounded : StdModel u id M) (B μ : ℝ) :
    Cholesky.rightLooking.Meets I (Cholesky.rightLookingRelativeSpec M id u B μ) :=
  Cholesky.rightLooking_meets_relative (RoundedScalarBlas.model_laws h).1 rounded
end Scalars

example {cost : Standard.Costing} {I : Interp RCLikeBlas.Operation CmpTst ℝ}
    (h : (ExactBlas.model P cost).contracts d x I) :
    MGS.factorRoutine.Meets I (MGS.factorSpec ℝ) := by
  obtain ⟨hs, hb, hc⟩ := ExactBlas.laws h
  exact MGS.factorRoutine_meets hs hb hc

example {cost : Standard.Costing} {I : Interp RCLikeBlas.Operation CmpTst ℝ}
    (h : (ExactBlas.model P cost).contracts d x I) :
    (CGS2.cgs2ExtendRoutine 0).Meets I (exactExtendSpec id) := by
  obtain ⟨hs, hb, hc⟩ := ExactBlas.laws h
  exact CGS2.cgs2ExtendRoutine_meets_exact hs RCLikeBlas.exactModel_real hb.toExactBlas1
    (fun _ => trivial) hc
