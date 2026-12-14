import Mathlib.Geometry.Convex.Cone.TensorProduct

open TensorProduct Module
variable {R : Type*} [CommRing R] [LinearOrder R] [IsStrictOrderedRing R]
variable {G : Type*} [AddCommGroup G] [Module R G]
variable {H : Type*} [AddCommGroup H] [Module R H]
namespace PointedCone
variable {C₁ C₁' : PointedCone R G} {C₂ C₂' : PointedCone R H} {z : G ⊗[R] H}
variable {G' H' : Type*} [AddCommGroup G'] [Module R G'] [AddCommGroup H'] [Module R H']

theorem lhs_maxTensorProduct_map_le (f : G →ₗ[R] G') (g : H →ₗ[R] H')
    (C₁ : PointedCone R G) (C₂ : PointedCone R H) :
    (maxTensorProduct C₁ C₂).map (TensorProduct.map f g) ≤
      maxTensorProduct (C₁.map f) (C₂.map g) := by
  rintro _ ⟨w, hw, rfl⟩
  simp only [SetLike.mem_coe, mem_maxTensorProduct] at hw ⊢
  intro φ hφ ψ hψ
  have h_eq : ((dualDistrib R G' H') (φ ⊗ₜ[R] ψ)).comp (TensorProduct.map f g) =
      ((dualDistrib R G H) ((φ.comp f) ⊗ₜ[R] (ψ.comp g))) :=
    TensorProduct.ext' fun x y ↦ by simp [map_tmul]
  convert hw (φ.comp f) (fun x hx ↦ hφ ⟨x, hx, rfl⟩) (ψ.comp g) (fun y hy ↦ hψ ⟨y, hy, rfl⟩)
  congrm $h_eq w

end PointedCone
