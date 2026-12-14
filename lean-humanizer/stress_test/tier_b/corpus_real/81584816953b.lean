import Mathlib.CategoryTheory.Sites.EqualizerSheafCondition

universe t w v u
namespace CategoryTheory
open Opposite CategoryTheory Category Limits Sieve
namespace Equalizer
variable {C : Type u} [Category.{v} C] (P : Cᵒᵖ ⥤ Type (max v u)) {X : C} (R : Presieve X)
  (S : Sieve X)
noncomputable section
variable {P R}
variable (P R)
namespace Sieve
variable {P S}
variable (P S)
end Sieve
namespace Presieve
variable [R.HasPairwisePullbacks]
namespace Arrows
variable (P : Cᵒᵖ ⥤ Type w) {X : C} (S : Sieve X)
open Presieve
variable {B : C} {I : Type t} [Small.{w} I] (X : I → C) (π : (i : I) → X i ⟶ B)
    [(Presieve.ofArrows X π).HasPairwisePullbacks]

theorem FirstObj.lhs_ext (z₁ z₂ : FirstObj P X) (h : ∀ i, (Pi.π _ i : FirstObj P X ⟶ _) z₁ =
    (Pi.π _ i : FirstObj P X ⟶ _) z₂) : z₁ = z₂ := by
  apply Limits.Types.limit_ext
  rintro ⟨i⟩
  exact h i

end Arrows
end Presieve
end
end Equalizer
end CategoryTheory
