import Mathlib.Algebra.Category.ModuleCat.Basic

set_option doc.verso true
set_option doc.verso.suggestions false
open CategoryTheory
open CategoryTheory.Limits
open CategoryTheory.Limits.WalkingParallelPair
universe v u
variable (R : Type u) [Ring R]
namespace ModuleCat
section
variable {R}
end
variable {R}
end ModuleCat
variable {R}
variable {X₁ X₂ : Type v}
open ModuleCat
section
namespace CategoryTheory.Iso
variable {X Y : ModuleCat R}
end CategoryTheory.Iso
end
namespace ModuleCat
section AddCommGroup
variable {M N : ModuleCat.{v} R}
end AddCommGroup
section SMul
variable {M N : ModuleCat.{v} R} {S : Type*} [Monoid S] [DistribMulAction S N] [SMulCommClass R S N]
end SMul
section Module
variable {M N : ModuleCat.{v} R} {S : Type*} [Semiring S] [Module S N] [SMulCommClass R S N]
end Module
section
universe u₀
namespace Algebra
variable {S₀ : Type u₀} [CommSemiring S₀] {S : Type u} [Ring S] [Algebra S₀ S]
variable {M N : ModuleCat.{v} S}
end Algebra
section
variable {S : Type u} [CommRing S]
variable {X Y X' Y' : ModuleCat.{v} S}
end
end
variable (M N : ModuleCat.{v} R)
section
variable {A : AddCommGrpCat} (φ : R →+* End A)
end
section
variable {M N}
  (φ : (forget₂ (ModuleCat R) AddCommGrpCat).obj M ⟶
      (forget₂ (ModuleCat R) AddCommGrpCat).obj N)
  (hφ : ∀ (r : R), φ ≫ (N.smul r).asHom = (M.smul r).asHom ≫ φ)
end
end ModuleCat
section Bilinear
variable {R : Type*} [CommRing R]
namespace ModuleCat
end ModuleCat
end Bilinear

theorem LinearMap.lhs_comp_id_moduleCat
    {R} [Ring R] {G : ModuleCat.{u} R} {H : Type u} [AddCommGroup H] [Module R H] (f : G →ₗ[R] H) :
    f.comp (𝟙 G : G ⟶ G).hom = f := by simp

