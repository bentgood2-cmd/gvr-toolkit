import Mathlib.Data.Finset.CastCard

open Nat
namespace Finset
variable {α R : Type*} {s t : Finset α} {a : α}
variable [DecidableEq α] [AddGroupWithOne R]

theorem lhs_cast_card_sdiff (h : s ⊆ t) : (#(t \ s) : R) = #t - #s := by
  rw [card_sdiff_of_subset h, Nat.cast_sub (card_mono h)]

end Finset
