import Mathlib.NumberTheory.LSeries.HurwitzZetaOdd

noncomputable section
open Complex
open CharZero Filter Topology Asymptotics Real Set MeasureTheory
open scoped ComplexConjugate
namespace HurwitzZeta
section kernel_defs
end kernel_defs
section sum_formulas
end sum_formulas
section asymp
end asymp
section FEPair
end FEPair

theorem lhs_hurwitzZetaOdd_neg (a : UnitAddCircle) (s : ℂ) :
    hurwitzZetaOdd (-a) s = -hurwitzZetaOdd a s := by
  simp_rw [hurwitzZetaOdd, completedHurwitzZetaOdd_neg, neg_div]

end HurwitzZeta
end
