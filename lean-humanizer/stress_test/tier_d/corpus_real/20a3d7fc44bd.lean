import Mathlib.Analysis.InnerProductSpace.TwoDim

noncomputable section
open scoped RealInnerProductSpace ComplexConjugate
open Module
attribute [local instance] FiniteDimensional.of_fact_finrank_eq_two
variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E] [Fact (finrank ℝ E = 2)]
  (o : Orientation ℝ E (Fin 2))
namespace Orientation
local notation "ω" => o.areaForm

theorem lhs_areaForm_le (x y : E) : ω x y ≤ ‖x‖ * ‖y‖ := by
  simpa [areaForm_to_volumeForm, Fin.prod_univ_succ] using o.volumeForm_apply_le ![x, y]

end Orientation
end
