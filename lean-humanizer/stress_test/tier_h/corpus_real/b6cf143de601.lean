import Mathlib.CategoryTheory.Bicategory.Adjunction.Basic

namespace CategoryTheory
open Category Bicategory
universe w₁ w₂ v₁ v₂ u₁ u₂
variable {B : Type u₁} [Bicategory.{w₁, v₁} B] {C : Type u₂} [Bicategory.{w₂, v₂} C]
  {a b c : B} {f : a ⟶ b} {g : b ⟶ a}
namespace Bicategory
namespace Adjunction
section Composition
variable {f₁ : a ⟶ b} {g₁ : b ⟶ a} {f₂ : b ⟶ c} {g₂ : c ⟶ b}
end Composition
end Adjunction
noncomputable section
variable (η : 𝟙 a ≅ f ≫ g) (ε : g ≫ f ≅ 𝟙 b)
namespace Equivalence
end Equivalence
end
section
end
end Bicategory
namespace Pseudofunctor
variable (F : Pseudofunctor B C) (adj : f ⊣ g)

theorem lhs_rightZigzag_map :
    rightZigzag ((F.mapId a).inv ≫ F.map₂ adj.unit ≫ (F.mapComp f g).hom)
      ((F.mapComp g f).inv ≫ F.map₂ adj.counit ≫ (F.mapId b).hom) =
    F.map g ◁ (F.mapId a).inv ⊗≫ (F.mapComp g (𝟙 a)).inv ≫
      F.map₂ (rightZigzag adj.unit adj.counit) ≫
        (F.mapComp (𝟙 b) g).hom ⊗≫ (F.mapId b).hom ▷ F.map g := by
  simp [rightZigzag, bicategoricalComp, F.map₂_iso_inv]

end Pseudofunctor
end CategoryTheory
