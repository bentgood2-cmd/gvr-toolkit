import Mathlib.CategoryTheory.FiberedCategory.HomLift

universe u₁ v₁ u₂ v₂
open CategoryTheory Category
variable {𝒮 : Type u₁} {𝒳 : Type u₂} [Category.{v₁} 𝒳] [Category.{v₂} 𝒮] (p : 𝒳 ⥤ 𝒮)
namespace CategoryTheory
namespace IsHomLift
section
variable {R S : 𝒮} {a b : 𝒳}
variable (f : R ⟶ S) (φ : a ⟶ b) [p.IsHomLift f φ]
end

theorem lhs_of_fac {R S : 𝒮} {a b : 𝒳} (f : R ⟶ S) (φ : a ⟶ b) (ha : p.obj a = R) (hb : p.obj b = S)
    (h : f = eqToHom ha.symm ≫ p.map φ ≫ eqToHom hb) : p.IsHomLift f φ := by
  subst ha hb h; simp

end IsHomLift
end CategoryTheory
