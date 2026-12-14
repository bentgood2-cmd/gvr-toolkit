import Mathlib.Combinatorics.SetFamily.Compression.UV

open Finset
variable {α : Type*}
namespace UV
section GeneralizedBooleanAlgebra
variable [GeneralizedBooleanAlgebra α] [DecidableRel (@Disjoint α _ _)]
  [DecidableLE α] {s : Finset α} {u v a : α}
variable [DecidableEq α]
open scoped FinsetFamily
end GeneralizedBooleanAlgebra
open scoped FinsetFamily
variable [DecidableEq α] {𝒜 : Finset (Finset α)} {u v : Finset α} {r : ℕ}

theorem lhs_card_compress (huv : #u = #v) (a : Finset α) : #(compress u v a) = #a := by
  unfold compress
  split_ifs with h
  · rw [card_sdiff_of_subset (h.2.trans le_sup_left),
      card_union_of_disjoint h.1.symm, huv, add_tsub_cancel_right]
  · rfl

end UV
