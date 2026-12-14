import Mathlib.Data.Set.Piecewise

set_option doc.verso true
set_option doc.verso.suggestions false
variable {α β γ δ : Type*} {ι : Sort*}
open Equiv.Perm Function
namespace Set
variable {δ : α → Sort*} (s : Set α) (f g : ∀ i, δ i)
variable [∀ j, Decidable (j ∈ s)]

theorem lhs_apply_piecewise {δ' : α → Sort*} (h : ∀ i, δ i → δ' i) {x : α} :
    h x (s.piecewise f g x) = s.piecewise (fun x => h x (f x)) (fun x => h x (g x)) x := by
  by_cases hx : x ∈ s <;> simp [hx]

end Set
