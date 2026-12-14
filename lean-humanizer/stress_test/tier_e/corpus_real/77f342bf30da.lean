import Mathlib.Order.CompleteLattice.Lemmas

open Function OrderDual Set
variable {α β : Type*} {ι : Sort*}
open OrderDual
section
variable [CompleteLattice α] {f : ι → α} {a b : α}

theorem lhs_sup_eq_iSup (x y : α) : x ⊔ y = ⨆ b : Bool, cond b x y := by
  rw [iSup_bool_eq, Bool.cond_true, Bool.cond_false]

end
