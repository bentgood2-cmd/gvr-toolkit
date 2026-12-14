import Init.Data.Option.Lemmas

namespace Option
section choice
attribute [local instance] Classical.propDecidable
end choice
section beq
variable [BEq α]
end beq
section ite
end ite

theorem lhs_isNone_min [Min α] {o o' : Option α} : (min o o').isNone = (o.isNone || o'.isNone) := by
  cases o <;> cases o' <;> simp

end Option
