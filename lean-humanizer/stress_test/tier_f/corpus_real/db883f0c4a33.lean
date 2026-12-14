import Mathlib.CategoryTheory.Subobject.Basic

universe w' w v₁ v₂ v₃ u₁ u₂ u₃
noncomputable section
namespace CategoryTheory
open CategoryTheory CategoryTheory.Category CategoryTheory.Limits
variable {C : Type u₁} [Category.{v₁} C] {X Y Z : C}
variable {D : Type u₂} [Category.{v₂} D]
namespace Subobject
section
attribute [local ext] CategoryTheory.Comma
end
end Subobject
namespace MonoOver
variable {P Q : MonoOver X} (f : P ⟶ Q)
end MonoOver
open CategoryTheory.Limits
namespace Subobject
section Limits
variable {J : Type u₃} [Category.{v₃} J]
end Limits
section Colimits
variable [HasCoproducts C] [HasStrongEpiMonoFactorisations C]
end Colimits
section Pullback
variable [HasPullbacks C]
end Pullback
section Map
end Map
section Exists
variable [HasImages C]

theorem lhs_pullback_exists_eq_self_of_mono (f : X ⟶ Y) [Mono f] [HasPullbacks C]
    (X' : Subobject X) : (pullback f).obj ((«exists» f).obj X') = X' := by
  rw [exists_iso_map, pullback_map_self]

end Exists
end Subobject
end CategoryTheory
end
