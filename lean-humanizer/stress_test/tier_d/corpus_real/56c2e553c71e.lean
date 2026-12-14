import Mathlib.Order.Interval.Finset.Fin

open Finset Function
namespace Fin
variable (n : ℕ)
variable {n}
variable {m : ℕ} (a b : Fin n)
section val
end val
section castLE
end castLE
section castAdd
end castAdd
section cast

theorem lhs_finsetImage_cast_Ico (h : n = m) (i j : Fin n) :
    (Ico i j).image (.cast h) = Ico (i.cast h) (j.cast h) := by
  simp [← coe_inj]

end cast
end Fin
