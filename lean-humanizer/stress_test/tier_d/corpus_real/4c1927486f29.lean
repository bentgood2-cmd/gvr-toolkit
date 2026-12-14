import Mathlib.SetTheory.Ordinal.CantorNormalForm

universe u
open List
namespace Ordinal.CNF
open AList Finsupp

theorem lhs_coeff_zero_apply (b e : Ordinal) : coeff b 0 e = 0 := by
  apply coeff_of_notMem_CNF
  simp

end Ordinal.CNF
