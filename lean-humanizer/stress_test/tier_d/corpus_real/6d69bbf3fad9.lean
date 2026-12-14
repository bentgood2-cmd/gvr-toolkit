import Mathlib.Basic.Logic.Basic

open Function
section Miscellany
section CommSimproc
open Lean Meta Simp
end CommSimproc
variable {α : Sort*}
end Miscellany
section Propositional
variable {a b : Prop}
end Propositional
section Equality
universe u
variable {α β : Sort u} {e : β = α} {a : α} {b : β}
end Equality
section Quantifiers
section Dependent
variable {α : Sort*} {β : α → Sort*} {γ : ∀ a, β a → Sort*}
end Dependent
variable {α β : Sort*} {p : α → Prop}

theorem lhs_exists_or_forall_not (P : α → Prop) : (∃ a, P a) ∨ ∀ a, ¬P a := by
  rw [← not_exists]; exact em _

end Quantifiers
