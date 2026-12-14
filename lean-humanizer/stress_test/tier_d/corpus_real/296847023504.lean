import Mathlib.Analysis.InnerProductSpace.TwoDim

noncomputable section
open scoped RealInnerProductSpace ComplexConjugate
open Module
attribute [local instance] FiniteDimensional.of_fact_finrank_eq_two
variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E] [Fact (finrank ℝ E = 2)]
  (o : Orientation ℝ E (Fin 2))
namespace Orientation
local notation "ω" => o.areaForm
local notation "J" => o.rightAngleRotation

theorem lhs_rightAngleRotation_symm :
    LinearIsometryEquiv.symm J = LinearIsometryEquiv.trans J (LinearIsometryEquiv.neg ℝ) := by
  rw [rightAngleRotation]
  exact LinearIsometryEquiv.toLinearIsometry_injective rfl

end Orientation
end
