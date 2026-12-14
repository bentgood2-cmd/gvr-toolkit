import Mathlib.Data.PFun

open Function
namespace PFun
variable {α β γ δ ε ι : Type*}

theorem lhs_ran_coe (f : α → β) : (↑f : α →. β).ran = Set.range f := by
  ext x
  simp [ran, eq_comm]

end PFun
