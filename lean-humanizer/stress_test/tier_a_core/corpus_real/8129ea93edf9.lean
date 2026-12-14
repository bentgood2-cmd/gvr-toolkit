import Init.Data.Option.Lemmas

namespace Option
section choice
attribute [local instance] Classical.propDecidable
end choice
section beq
variable [BEq α]
end beq
section ite

theorem lhs_isSome_dite {p : Prop} {_ : Decidable p} {b : p → β} :
    (if h : p then some (b h) else none).isSome = true ↔ p := by
  split <;> simpa

end ite
end Option
