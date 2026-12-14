import Mathlib.Algebra.Category.ModuleCat.ChangeOfRings

open CategoryTheory Limits
namespace ModuleCat
universe v u₁ u₂ u₃ w
namespace RestrictScalars
variable {R : Type u₁} {S : Type u₂} [Ring R] [Ring S] (f : R →+* S)
variable (M : ModuleCat.{v} S)
end RestrictScalars
section
variable {R : Type u₁} [Ring R] (f : R →+* R)
variable (hf : f = RingHom.id R)
variable (R)
end
section
variable {R₁ : Type u₁} {R₂ : Type u₂} {R₃ : Type u₃} [Ring R₁] [Ring R₂] [Ring R₃]
  (f : R₁ →+* R₂) (g : R₂ →+* R₃) (gf : R₁ →+* R₃)
variable (hgf : gf = g.comp f)
end
namespace Algebra
end Algebra
open TensorProduct
variable {R : Type u₁} {S : Type u₂} [CommRing R] [CommRing S] (f : R →+* S)
section ModuleCat.Unbundled
variable (M : Type v) [AddCommMonoid M] [Module R M]
end Unbundled
open scoped ChangeOfRings
namespace ExtendScalars
variable (M : ModuleCat.{v} R)
end ExtendScalars
namespace ExtendScalars
variable {R : Type u₁} {S : Type u₂} [CommRing R] [CommRing S] (f : R →+* S)
variable {f}
end ExtendScalars
namespace CoextendScalars
variable {R : Type u₁} {S : Type u₂} [Ring R] [Ring S] (f : R →+* S)
section Unbundled
variable (M : Type v) [AddCommMonoid M] [Module R M]
end Unbundled
variable (M : ModuleCat.{v} R)
end CoextendScalars
namespace CoextendScalars
variable {R : Type u₁} {S : Type u₂} [Ring R] [Ring S] (f : R →+* S)
end CoextendScalars
namespace RestrictionCoextensionAdj
variable {R : Type u₁} {S : Type u₂} [Ring R] [Ring S] (f : R →+* S)
end RestrictionCoextensionAdj
namespace ExtendRestrictScalarsAdj
open TensorProduct
variable {R : Type u₁} {S : Type u₂} [CommRing R] [CommRing S] (f : R →+* S)

theorem Counit.lhs_map_apply_one_tmul {Y : ModuleCat S} (y : Y) :
    Counit.map f ((1 : S) ⊗ₜ[R] y) = y := by
  change (1 : S) • y = y
  simp

end ExtendRestrictScalarsAdj
end ModuleCat
