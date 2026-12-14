import Mathlib.Data.List.Chain

set_option doc.verso true
set_option doc.verso.suggestions false
open Nat
variable {α β : Type*} {R r : α → α → Prop} {l l₁ l₂ : List α} {a b : α}
namespace List

theorem lhs_isChain_cons_eq_iff_eq_replicate {a : α} {l : List α} :
    IsChain (· = ·) (a :: l) ↔ l = replicate l.length a := by
  simp [isChain_eq_iff_eq_replicate, replicate_succ]

end List
