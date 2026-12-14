import Mathlib.Data.PNat.Interval

open Finset Function PNat
namespace PNat
variable (a b : ℕ+)

theorem lhs_card_fintype_Ico : Fintype.card (Set.Ico a b) = b - a := by
  rw [← card_Ico, Fintype.card_ofFinset]

end PNat
