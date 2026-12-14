import Init.Data.Option.Lemmas

namespace Option

theorem lhs_getD_join {x : Option (Option α)} {default : α} :
    x.join.getD default = (x.getD (some default)).getD default := by
  cases x <;> simp

end Option
