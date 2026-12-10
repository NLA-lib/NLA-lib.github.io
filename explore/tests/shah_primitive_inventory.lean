import NLAlib.Eigensolvers.SpectralBisection.Schedule
import NLAlib.Eigensolvers.SpectralSubdivision.Scalar
/-! Compare the primitive leaves of both cost trees with the instrumented norm and bisection
programs. Visiting both sides of each branch detects operations absent from the syntax. -/
open NLAlib NLAlib.Ops NLAlib.SpectralSubdivision
private abbrev Op := ScalarOperation ⊕ Bookkeeping
private abbrev Q := ScalarIndex.Queries
private def opname : Op → String
  | .inl (.inl (.inl (.lit _))) => "scalar-literal"
  | .inl (.inl (.inl .add)) => "addition"
  | .inl (.inl (.inl .sub)) => "subtraction"
  | .inl (.inl (.inl .mul)) => "multiplication"
  | .inl (.inl (.inl .div)) => "division"
  | .inl (.inl (.inl .neg)) => "negation"
  | .inl (.inl (.inl .sqrt)) => "square-root"
  | .inl (.inl (.inl .copy)) => "scalar-copy"
  | .inl (.inr .lit) => "index-literal"
  | .inl (.inr .copy) => "index-copy"
  | .inl (.inr .toScalar) => "index-to-scalar"
  | .inr .indexVar => "read-index-variable"
  | .inr .indexConst => "read-index-constant"
  | .inr .indexAdd => "index-addition"
  | .inr .indexMul => "index-multiplication"
  | .inr .indexSub => "index-subtraction"
  | .inr .indexDiv => "index-division"
  | .inr .operand => "resolve-operand-address"
  | .inr .skip => "skip"
  | .inr .sequence => "sequence"
  | .inr .branch => "choose-branch"
  | .inr .loop => "loop-control"
  | .inr .round => "loop-iteration"
  | .inr .exit => "early-loop-exit"
  | .inr .bindIdx => "bind-index"
  | .inr .allocate => "allocate-buffer"
  | .inr .release => "release-buffer"
  | .inr .frame => "enter-procedure-frame"
  | .inl (.inl (.inr (.draw k))) =>
    if k == Stream.gauss then "gaussian-draws" else if k == Stream.unif then "uniform-draws" else "tape-draw"
private def qname : Q → String
  | .inl .lt => "less-than"
  | .inl .le => "less-than-or-equal"
  | .inl .eq => "equality"
  | .inl .isZero => "zero-test"
  | .inl .isPos => "positive-test"
  | .inr .toNat => "read-unsigned-index"
  | .inr .scalarFloor => "floor-scalar-to-index"


private def denseName : DenseOp ⊕ Bookkeeping → String
  | .inl (.scalar s) => opname (.inl (.inl (.inl s)))
  | .inl (.sample s) => opname (.inl (.inl (.inr s)))
  | .inl (.index s) => opname (.inl (.inr s))
  | .inl (.matrix .mul) => "matrix-multiply"
  | .inl (.matrix .qr) => "full-qr"
  | .inl (.matrix .trsm) => "right-upper-triangular-solve"
  | .inr b => opname (.inr b)

private def items {O : Type} (name : O → String) : Stmt O Q → List String
  | .skip | .abort => []
  | .call o _ _ _ => [name o]
  | .seq s t => (items name s ++ items name t).eraseDups
  | .ite q _ _ s t | .whileFuel _ q _ _ s t => (qname q :: (items name s ++ items name t)).eraseDups
  | .bindIdx q _ _ s => (qname q :: items name s).eraseDups
  | .allocAs _ _ s | .note _ s | .frame _ _ s | .loop _ s => items name s
private def audit : IO Unit := do
  let prog := (SpectralBisection.bisectionProgram (Op := DenseOp) (Tst := Q)).body
  let norm : Stmt DenseOp Q := Schur.frobNormStage
  let scalar := (items opname (norm.link scalarTable).instrument ++
    items opname (prog.link scalarTable).instrument).eraseDups
  IO.println s!"float-machine: {(items denseName norm.instrument ++ items denseName prog.instrument).eraseDups.mergeSort}"
  IO.println s!"classical-dense: {scalar.mergeSort}"
#eval audit
