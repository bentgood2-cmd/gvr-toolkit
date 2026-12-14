import Mathlib.Geometry.Euclidean.Sphere.Basic

noncomputable section
open scoped RealInnerProductSpace
namespace EuclideanGeometry
variable {V : Type*} (P : Type*)
open Module
variable {P}
section MetricSpace
variable [MetricSpace P]
end MetricSpace
section NormedSpace
variable [NormedAddCommGroup V] [NormedSpace ℝ V] [MetricSpace P] [NormedAddTorsor V P]
namespace Sphere
variable {s : Sphere P} {p₁ p₂ p₃ : P}
end Sphere
end NormedSpace
section EuclideanSpace
variable [NormedAddCommGroup V] [InnerProductSpace ℝ V] [MetricSpace P] [NormedAddTorsor V P]

theorem Cospherical.lhs_inclusion_iff {S₁ S₂ : AffineSubspace ℝ P} [Nonempty S₁] {ps : Set S₁}
    [S₁.direction.HasOrthogonalProjection] [S₂.direction.HasOrthogonalProjection] (hS : S₁ ≤ S₂) :
    Cospherical (AffineSubspace.inclusion hS '' ps) ↔ Cospherical ps := by
  have : Nonempty S₂ := by obtain ⟨p⟩ := ‹Nonempty S₁›; exact ⟨⟨p, hS p.property⟩⟩
  simp [(Cospherical.subtype_val_iff (S := S₂) (ps := AffineSubspace.inclusion hS '' ps)).symm,
    Set.image_image]

end EuclideanSpace
end EuclideanGeometry
end
