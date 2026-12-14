import Mathlib.CategoryTheory.Sites.Sieves.Functoriality

set_option doc.verso true
set_option doc.verso.suggestions false
universe v₁ v₂ v₃ u₁ u₂ u₃
namespace CategoryTheory
open Category
variable {C : Type u₁} [Category.{v₁} C] {D : Type u₂} [Category.{v₂} D] (F : C ⥤ D)
variable {X Y Z : C} (f : Y ⟶ X)
namespace Presieve
section FunctorPushforward
variable {E : Type u₃} [Category.{v₃} E] (G : D ⥤ E)
section
variable {F}
end
end FunctorPushforward
end Presieve
namespace Sieve
section Functor
variable {E : Type u₃} [Category.{v₃} E] (G : D ⥤ E)

theorem lhs_functorPullback_pullback {X Y : C} (f : X ⟶ Y) (S : Sieve (F.obj Y)) :
    functorPullback F (pullback (F.map f) S) = pullback f (functorPullback F S) := by
  ext
  simp

end Functor
end Sieve
end CategoryTheory
