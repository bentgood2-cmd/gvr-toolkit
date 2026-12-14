import Mathlib.Geometry.Euclidean.Incenter.Basic

open EuclideanGeometry
open scoped Finset RealInnerProductSpace
variable {V P : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V] [MetricSpace P]
variable [NormedAddTorsor V P]
variable {V₂ P₂ : Type*} [NormedAddCommGroup V₂] [InnerProductSpace ℝ V₂] [MetricSpace P₂]
variable [NormedAddTorsor V₂ P₂]
noncomputable section
namespace Affine
namespace Simplex
variable {m n : ℕ} [NeZero m] [NeZero n] (s : Simplex ℝ P n)

theorem lhs_exradius_univ : s.exradius Finset.univ = s.inradius := by
  rw [exradius, exsphere_univ, insphere_radius]

end Simplex
end Affine
end
