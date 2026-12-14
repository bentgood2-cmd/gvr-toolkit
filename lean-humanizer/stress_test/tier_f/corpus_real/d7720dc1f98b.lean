import Mathlib.CategoryTheory.Profunctor.Comp

universe w w' v u
open Opposite
namespace CategoryTheory
namespace Profunctor
section Composition
section Definition
variable {C : Type*} [Category* C] {D : Type u} [Category.{v} D] {E : Type*} [Category* E]
open Limits
end Definition
section Whisker
open TypeCat Limits Types
variable {C D E : Type u} [Category* C] [Category* D] [Category* E]
section Left
variable (P : Profunctor.{max u w} C D) {Q R : Profunctor.{max u w} D E} (f : Q ⟶ R)
end Left
section Right
variable {P Q : Profunctor.{max u w} C D} (R : Profunctor.{max u w} D E) (f : P ⟶ Q)
end Right
end Whisker
section LeftUnitor
variable {C : Type u} [Category.{u} C] {D : Type u} [Category* D]
open Limits TypeCat

theorem lhs_id_whiskerLeft {P Q : Profunctor.{u} C D} (f : P ⟶ Q) :
    (Profunctor.id (C := C)).whiskerLeft f =
      (P.leftUnitor).hom ≫ f ≫ (Q.leftUnitor).inv := by
  rw [← cancel_epi (P.leftUnitor).inv]
  ext
  simp [chosenCoend.map_apply]

end LeftUnitor
end Composition
end Profunctor
end CategoryTheory
