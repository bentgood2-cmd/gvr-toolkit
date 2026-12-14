import Mathlib.Order.Interval.Finset.Fin

open Finset Function
namespace Fin
variable (n : ℕ)
variable {n}
variable {m : ℕ} (a b : Fin n)
section val

theorem lhs_finsetImage_val_Iic : (Iic a).image val = Iic (a : ℕ) := by simp [← coe_inj]

end val
end Fin
