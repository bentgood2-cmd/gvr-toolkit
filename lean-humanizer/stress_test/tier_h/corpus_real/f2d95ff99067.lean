import Mathlib.Data.Set.PowersetCard

variable (α : Type*)
variable {α} {n : ℕ}
namespace Set.powersetCard
open Finset Set Function
section map
variable (n) {β : Type*}
end map
section of
variable (n) (β : Type*)
end of
section compl
variable [DecidableEq α] [Fintype α] {m : ℕ} (hm : m + n = Fintype.card α)
variable {hm}
end compl
section disjUnion
variable {m : ℕ} {s : powersetCard α m} {t : powersetCard α n} (hst : Disjoint s.val t.val)
variable {hst}
end disjUnion
variable (α n)
variable {α n}

theorem lhs_nontrivial_iff [Finite α] :
    Nontrivial (powersetCard α n) ↔ 0 < n ∧ n < Nat.card α := by
  rw [← Finite.one_lt_card_iff_nontrivial, powersetCard.card, Nat.one_lt_iff_ne_zero_and_ne_one,
    ne_eq, Nat.choose_eq_zero_iff, ne_eq, Nat.choose_eq_one_iff]
  grind

end Set.powersetCard
