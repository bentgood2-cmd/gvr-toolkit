import Mathlib.Geometry.Euclidean.Volume.Basic

open MeasureTheory Measure
namespace Affine.Simplex
variable {V P : Type*}
variable [NormedAddCommGroup V] [InnerProductSpace ℝ V] [MetricSpace P] [NormedAddTorsor V P]
variable {V₂ P₂ : Type*}
variable [NormedAddCommGroup V₂] [InnerProductSpace ℝ V₂] [MetricSpace P₂] [NormedAddTorsor V₂ P₂]

theorem lhs_volume_map {n : ℕ} (s : Simplex ℝ P n) (f : P →ᵃⁱ[ℝ] P₂) :
    (s.map f.toAffineMap f.injective).volume = s.volume := by
  induction n with
  | zero => simp
  | succ n ih => simp [volume_eq _ 0, height_map, faceOpposite_map, ih]

end Affine.Simplex
