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

theorem lhs_forall_or_imp_or_self_right_left {P Q R : α → Prop} :
    (∀ a, P a ∨ Q a → Q a ∨ R a) ↔ (∀ a, P a → Q a ∨ R a) := by
  simp only [or_imp, imp_or_left_iff_true, and_true]

end quantifiers
