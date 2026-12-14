import Mathlib.Geometry.Euclidean.Angle.Unoriented.Affine

noncomputable section
open Real
namespace EuclideanGeometry
open InnerProductGeometry
variable {V P : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V] [MetricSpace P]
  [NormedAddTorsor V P] {p p₀ : P}

theorem _root_.Wbtw.lhs_angle_eq_right {p₂ p₃ p : P} (p₁ : P) (h : Wbtw ℝ p₂ p₃ p) (hp₃p₂ : p₃ ≠ p₂) :
    ∠ p₁ p₂ p₃ = ∠ p₁ p₂ p := by
  by_cases hp₃p : p₃ = p; · simp [hp₃p]
  exact Sbtw.angle_eq_right _ ⟨h, hp₃p₂, hp₃p⟩

end EuclideanGeometry
end
