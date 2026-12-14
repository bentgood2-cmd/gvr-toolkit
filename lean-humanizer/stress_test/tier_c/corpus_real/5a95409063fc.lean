import Mathlib.Geometry.Manifold.Riemannian.PathELength

open Set MeasureTheory
open scoped Manifold ENNReal ContDiff Topology
noncomputable section
variable
  {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
  {H : Type*} [TopologicalSpace H] {I : ModelWithCorners ℝ E H} {n : ℕ∞ω}
  {M : Type*} [TopologicalSpace M] [ChartedSpace H M]
namespace Manifold
variable [∀ (x : M), ENorm (TangentSpace% x)] {a b c a' b' : ℝ} {γ γ' : ℝ → M}

theorem lhs_pathELength_self : pathELength I γ a a = 0 := by
  simp [pathELength]

end Manifold
end
