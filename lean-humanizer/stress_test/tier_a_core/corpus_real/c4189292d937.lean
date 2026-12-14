import Init.Data.Option.Lemmas

namespace Option

theorem lhs_filter_some_pos (h : p a) : Option.filter p (some a) = some a := by
  rw [filter_some, ite_eq_left h]

end Option
