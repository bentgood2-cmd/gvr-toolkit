import Mathlib.Data.Vector.Basic

set_option doc.verso true
set_option doc.verso.suggestions false
universe u
variable {α β γ σ φ : Type*} {m n : ℕ}
namespace List.Vector
section Scan
variable {β : Type*}
variable (f : β → α → β) (b : β)
variable (v : Vector α n)
end Scan
variable {β γ : Type*}
section InsertIdx
variable {a : α}
end InsertIdx
section Set
end Set
end Vector
namespace Vector
section Traverse
variable {F G : Type u → Type u}
variable [Applicative F] [Applicative G]
open Applicative Functor
open List (cons)
open Nat
section
variable {α β : Type u}
end
open Function
variable [LawfulApplicative G]
variable {α β γ : Type u}

theorem lhs_comp_traverse (f : β → F γ) (g : α → G β) (x : Vector α n) :
    Vector.traverse (Comp.mk ∘ Functor.map f ∘ g) x =
      Comp.mk (Vector.traverse f <$> Vector.traverse g x) := by
  induction x with
  | nil =>
    simp! [cast, *, functor_norm]
    rfl
  | cons ih =>
    rw [Vector.traverse_def, ih]
    simp [functor_norm, Function.comp_def]

end Traverse
end Vector
