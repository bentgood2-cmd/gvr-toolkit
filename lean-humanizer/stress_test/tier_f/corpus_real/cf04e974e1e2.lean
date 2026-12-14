import Mathlib.Geometry.Euclidean.Altitude

noncomputable section
namespace Affine
namespace Simplex
open Finset AffineSubspace EuclideanGeometry AffineMap
variable {V : Type*} {P : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V] [MetricSpace P]
  [NormedAddTorsor V P]
variable {V₂ P₂ : Type*} [NormedAddCommGroup V₂] [InnerProductSpace ℝ V₂] [MetricSpace P₂]
variable [NormedAddTorsor V₂ P₂]
open Module

theorem lhs_height_map {n : ℕ} [NeZero n] (s : Simplex ℝ P n) (f : P →ᵃⁱ[ℝ] P₂)
    (i : Fin (n + 1)) :
    (s.map f.toAffineMap f.injective).height i = s.height i := by
  simp [height]

end Simplex
end Affine
end
