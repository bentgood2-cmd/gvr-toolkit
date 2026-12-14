import Mathlib.Analysis.Real.OfDigits

namespace Real

theorem lhs_ofDigits_const_last_eq_one_p {b : ℕ} (hb : 1 < b) :
    ofDigits (fun _ ↦ (⟨b - 1, Nat.sub_one_lt_of_lt hb⟩ : Fin b)) = 1 := by
  convert! ofDigits_const_last_eq_one (b - 1)
  · grind
  · constructor
    grind

end Real
