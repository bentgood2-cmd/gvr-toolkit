import Mathlib.AlgebraicGeometry.EllipticCurve.VariableChange

universe s u v w
namespace WeierstrassCurve
variable {R : Type u} [CommRing R] (W : WeierstrassCurve R)
section VariableChange
namespace VariableChange
variable (C C' : VariableChange R)
end VariableChange
variable (C : VariableChange R)

theorem lhs_variableChange_Δ : (C • W).Δ = C.u⁻¹ ^ 12 * W.Δ := by
  simp only [b₂, b₄, b₆, b₈, Δ, variableChange_a₁, variableChange_a₂, variableChange_a₃,
    variableChange_a₄, variableChange_a₆]
  ring1

end VariableChange
end WeierstrassCurve
