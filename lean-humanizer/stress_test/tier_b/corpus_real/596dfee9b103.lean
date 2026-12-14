import Mathlib.Data.Fintype.Powerset

variable {α : Type*}
open Finset
namespace Finset
variable [Fintype α] {s : Finset α} {k : ℕ}
variable (α)

theorem lhs_univ_filter_card_eq (k : ℕ) :
    ({s | #s = k} : Finset (Finset α)) = univ.powersetCard k := by ext; simp

end Finset
