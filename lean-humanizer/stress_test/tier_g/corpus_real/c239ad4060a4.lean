import Mathlib.CategoryTheory.Category.Preorder

universe u v
namespace Preorder
open CategoryTheory
end Preorder
namespace CategoryTheory
open Opposite
variable {X : Type u} [Preorder X]
end CategoryTheory
section
open CategoryTheory
variable {X : Type u} {Y : Type v} [Preorder X] [Preorder Y]
end
section Preorder
variable {X : Type u} {Y : Type v} [Preorder X] [Preorder Y]
namespace CategoryTheory.Functor
end CategoryTheory.Functor
namespace OrderHom
open CategoryTheory
end OrderHom
end Preorder
section PartialOrder
namespace CategoryTheory
variable {X : Type u} {Y : Type v} [PartialOrder X] [PartialOrder Y]
end CategoryTheory
end PartialOrder
open CategoryTheory

theorem PartialOrder.lhs_isIso_iff_eq {X : Type u} [PartialOrder X]
    {a b : X} (f : a ⟶ b) : IsIso f ↔ a = b := by
  constructor
  · intro _
    exact (asIso f).to_eq
  · rintro rfl
    rw [Subsingleton.elim f (𝟙 _)]
    infer_instance

