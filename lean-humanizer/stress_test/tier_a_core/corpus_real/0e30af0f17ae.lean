import Init.PropLemmas

set_option linter.missingDocs true -- keep it documented
section quantifiers
variable {p q : α → Prop} {b : Prop}
section forall_congr
variable {β : α → Sort _}
variable {γ : ∀ a, β a → Sort _}
variable {δ : ∀ a b, γ a b → Sort _}
variable {ε : ∀ a b c, δ a b c → Sort _}
end forall_congr
end quantifiers
section Mem
variable [Membership α β] {s t : β} {a b : α}
end Mem
attribute [local simp] Decidable.imp_iff_left_iff

theorem lhs_left_iff_ite_iff {p : Prop} [Decidable p] {x y : Prop} : (x ↔ (if p then x else y)) ↔ ¬ p → x = y := by
  split <;> simp_all

