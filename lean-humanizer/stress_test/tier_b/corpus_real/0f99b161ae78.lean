import Mathlib.CategoryTheory.Preadditive.Biproducts

open CategoryTheory
open CategoryTheory.Preadditive
open CategoryTheory.Limits
open CategoryTheory.Functor
open CategoryTheory.Preadditive
universe v v' u u'
noncomputable section
namespace CategoryTheory
variable {C : Type u} [Category.{v} C] [Preadditive C]
namespace Limits
section Fintype
variable {J : Type*} [Fintype J]
end Fintype
section Finite
variable {J : Type*} [Finite J]
end Finite
section HasBiproduct
variable {J : Type*} [Fintype J] {f : J → C} [HasBiproduct f]
end HasBiproduct
section HasFiniteBiproducts
variable {J K : Type} [Finite J] {f : J → C} [HasFiniteBiproducts C]
variable [Finite K]
end HasFiniteBiproducts

theorem lhs_inl_of_isLimit {X Y : C} {t : BinaryBicone X Y} (ht : IsLimit t.toCone) :
    t.inl = BinaryFan.IsLimit.lift ht (𝟙 X) 0 := by
  apply ht.uniq (BinaryFan.mk (𝟙 X) 0); rintro ⟨⟨⟩⟩ <;> simp

end Limits
end CategoryTheory
end
