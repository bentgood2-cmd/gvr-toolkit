import Init.PropLemmas

set_option linter.missingDocs true -- keep it documented

theorem lhs_and_or_right : (a ∧ b) ∨ c ↔ (a ∨ c) ∧ (b ∨ c) := by rw [@or_comm (a ∧ b), or_and_left, @or_comm c, @or_comm c]

