import Mathlib.Data.Matrix.ColumnRowPartitioned

namespace Matrix
variable {R : Type*}
variable {m m₁ m₂ n n₁ n₂ : Type*}

theorem lhs_fromRows_inj : Function.Injective2 (@fromRows R m₁ m₂ n) := by
  intro x1 x2 y1 y2
  simp [← Matrix.ext_iff]

end Matrix
