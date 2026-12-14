import Mathlib.CategoryTheory.Subobject.FactorThru

universe v₁ v₂ u₁ u₂
noncomputable section
open CategoryTheory CategoryTheory.Category CategoryTheory.Limits
variable {C : Type u₁} [Category.{v₁} C] {X Y Z : C}
namespace CategoryTheory
namespace MonoOver
end MonoOver
namespace Subobject
section Preadditive
variable [Preadditive C]

theorem lhs_factorThru_add {X Y : C} {P : Subobject Y} (f g : X ⟶ Y) (w : P.Factors (f + g))
    (wf : P.Factors f) (wg : P.Factors g) :
    P.factorThru (f + g) w = P.factorThru f wf + P.factorThru g wg := by
  ext
  simp

end Preadditive
end Subobject
end CategoryTheory
end
