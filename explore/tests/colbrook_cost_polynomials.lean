import NLAlib.Eigensolvers.SpectralSubdivision.Scalar
import NLAlib.Ops.OperationCount
/-! Symbolic audit of the scalar work displayed on the Colbrook implementation page.
Run from a built NLAlib checkout with the linked solver available. This computes
polynomial coefficients from the program syntax, without executing it on a matrix. -/
open NLAlib NLAlib.Ops NLAlib.SpectralSubdivision
set_option maxRecDepth 8192

private abbrev Op := ScalarOperation ⊕ Bookkeeping
private abbrev Q := ScalarIndex.Queries

-- Unit weights restricted to one instruction family, using the same size bounds
-- and branch sums as Stmt.countPoly.
private def poly {O T : Type} (op : O → CountPoly) (query : T → CountPoly) :
    Stmt O T → List CountPoly → CountPoly
  | .skip, _ | .abort, _ => []
  | .call o _ _ _, _ => op o
  | .seq s t, e => ((poly op query s e).add (poly op query t e)).normalize
  | .ite q _ _ s t, e => ((query q).add ((poly op query s e).add (poly op query t e))).normalize
  | .whileFuel f q _ _ s t, e =>
      let k := (f.upper e).normalize
      ((k.mul ((query q).add (poly op query s (e ++ [k])))).add (poly op query t (e ++ [k]))).normalize
  | .bindIdx q _ b s, e => ((query q).add (poly op query s (e ++ [(b.upper e).normalize]))).normalize
  | .allocAs _ _ s, e | .note _ s, e => poly op query s e
  | .loop n s, e =>
      let k := (n.upper e).normalize
      (k.mul (poly op query s (e ++ [k]))).normalize
  | .frame ds args s, e => poly op query s (ds.map (fun d => (d.upper e).normalize) ++
       args.map (fun a => (a.off.upper e).normalize))

private def opname : Op → String
  | .inl (.inl (.inl (.lit _))) => "ScalarOp.lit"
  | .inl (.inl (.inl .add)) => "ScalarOp.add"
  | .inl (.inl (.inl .sub)) => "ScalarOp.sub"
  | .inl (.inl (.inl .mul)) => "ScalarOp.mul"
  | .inl (.inl (.inl .div)) => "ScalarOp.div"
  | .inl (.inl (.inl .neg)) => "ScalarOp.neg"
  | .inl (.inl (.inl .sqrt)) => "ScalarOp.sqrt"
  | .inl (.inl (.inl .copy)) => "ScalarOp.copy"
  | .inl (.inr .lit) => "IndexOp.lit"
  | .inl (.inr .copy) => "IndexOp.copy"
  | .inl (.inr .toScalar) => "IndexOp.toScalar"
  | .inr .indexVar => "Bookkeeping.indexVar"
  | .inr .indexConst => "Bookkeeping.indexConst"
  | .inr .indexAdd => "Bookkeeping.indexAdd"
  | .inr .indexMul => "Bookkeeping.indexMul"
  | .inr .indexSub => "Bookkeeping.indexSub"
  | .inr .indexDiv => "Bookkeeping.indexDiv"
  | .inr .operand => "Bookkeeping.operand"
  | .inr .skip => "Bookkeeping.skip"
  | .inr .sequence => "Bookkeeping.sequence"
  | .inr .branch => "Bookkeeping.branch"
  | .inr .loop => "Bookkeeping.loop"
  | .inr .round => "Bookkeeping.round"
  | .inr .exit => "Bookkeeping.exit"
  | .inr .bindIdx => "Bookkeeping.bindIdx"
  | .inr .allocate => "Bookkeeping.allocate"
  | .inr .release => "Bookkeeping.release"
  | .inr .frame => "Bookkeeping.frame"
  | .inl (.inl (.inr (.draw k))) =>
    if k == Stream.gauss then "gauss" else if k == Stream.unif then "unif" else "other-stream"
private def qname : Q → String
  | .inl .lt => "CmpTst.lt"
  | .inl .le => "CmpTst.le"
  | .inl .eq => "CmpTst.eq"
  | .inl .isZero => "CmpTst.isZero"
  | .inl .isPos => "CmpTst.isPos"
  | .inr .toNat => "IdxTst.toNat"
  | .inr .scalarFloor => "IdxTst.scalarFloor"

-- Include signature members even when their count is zero.
private def names := [
  "ScalarOp.lit", "ScalarOp.add", "ScalarOp.sub", "ScalarOp.mul", "ScalarOp.div",
  "ScalarOp.neg", "ScalarOp.sqrt", "ScalarOp.copy", "IndexOp.lit", "IndexOp.copy",
  "IndexOp.toScalar", "gauss", "unif", "CmpTst.lt", "CmpTst.le", "CmpTst.eq",
  "CmpTst.isZero", "CmpTst.isPos", "IdxTst.toNat", "IdxTst.scalarFloor",
  "Bookkeeping.indexVar", "Bookkeeping.indexConst", "Bookkeeping.indexAdd", "Bookkeeping.indexMul",
  "Bookkeeping.indexSub", "Bookkeeping.indexDiv", "Bookkeeping.operand", "Bookkeeping.skip",
  "Bookkeeping.sequence", "Bookkeeping.branch", "Bookkeeping.loop", "Bookkeeping.round",
  "Bookkeeping.exit", "Bookkeeping.bindIdx", "Bookkeeping.allocate", "Bookkeeping.release",
  "Bookkeeping.frame"]

private def outer := programWith (subdivideWith (levelWith (visitLevelWith .skip)))
private def evaluateCounts : IO Unit := do
  for (name, scalar) in [("Addition", ScalarOp.add), ("Subtraction", .sub),
      ("Multiplication", .mul), ("Division", .div), ("Negation", .neg), ("Square root", .sqrt)] do
    let p := poly (fun (o : DenseOp) => match o with
      | .scalar s => if s == scalar then CountPoly.const 1 else []
      | _ => []) (fun (_ : Q) => [])
    IO.println s!"dense {name}|{(repr (p outer.body (Program.sizeBounds 3 5))).pretty 10000}|{(repr (p visitRank ((List.range 11).map CountPoly.var))).pretty 10000}"
  let outside := (outer.link scalarTable).body.instrument
  let rank := (visitRank.link scalarTable).instrument
  for name in "ALL" :: names do
    let weight := fun key => if name == "ALL" || name == key then CountPoly.const 1 else []
    let p := poly (weight ∘ opname) (weight ∘ qname)
    IO.println s!"{name}|{(repr (p outside (Program.sizeBounds 3 5))).pretty 10000}|{(repr (p rank ((List.range 11).map CountPoly.var))).pretty 10000}"
  IO.println s!"FULL|{(repr scalarSchurProgram.countPoly).pretty 10000}"
#eval evaluateCounts
