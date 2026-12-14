import Mathlib.Data.Fin.SuccPred

open Fin Nat Function
namespace Fin
variable {n m : ℕ}
section Succ
end Succ
section Pred
end Pred
section CastPred
end CastPred
section SuccAbove
variable {p : Fin (n + 1)} {i j : Fin n}

theorem lhs_succAbove_zero_apply (i : Fin n) : succAbove 0 i = succ i := by rw [succAbove_zero]

end SuccAbove
end Fin
