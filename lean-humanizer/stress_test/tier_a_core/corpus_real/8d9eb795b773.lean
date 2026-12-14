import Init.Data.Option.Lemmas

namespace Option
section choice
attribute [local instance] Classical.propDecidable
end choice
section beq
variable [BEq α]
end beq
section ite

theorem lhs_get_ite {p : Prop} {_ : Decidable p} (h) :
    (if p then some b else none).get h = b := by
  simpa using! get_dite (p := p) (fun _ => b) (by simpa using h)

end ite
end Option
