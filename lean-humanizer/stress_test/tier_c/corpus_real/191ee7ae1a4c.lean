import Mathlib.Analysis.SpecialFunctions.Trigonometric.Arctan

set_option doc.verso true
set_option doc.verso.suggestions false
noncomputable section
open Set Filter
open scoped Topology
namespace Real
variable {x y : ℝ}

theorem lhs_arccos_eq_arctan (h : 0 < x) : arccos x = arctan (√(1 - x ^ 2) / x) := by
  rw [arccos, eq_comm]
  refine arctan_eq_of_tan_eq ?_ ⟨?_, ?_⟩
  · rw_mod_cast [tan_pi_div_two_sub, tan_arcsin, inv_div]
  · linarith only [arcsin_le_pi_div_two x, pi_pos]
  · linarith only [arcsin_pos.2 h]

end Real
end
