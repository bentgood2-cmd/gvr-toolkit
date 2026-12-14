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
end SuccAbove
section PredAbove

theorem lhs_predAbove_castPred_of_lt (p i : Fin (n + 1)) (h : p < i) :
    (castPred p (Fin.ne_last_of_lt h)).predAbove i = pred i (Fin.ne_zero_of_lt h) := by
  rw [predAbove_of_castSucc_lt _ _ (castSucc_castPred _ _ ▸ h)]

end PredAbove
end Fin
