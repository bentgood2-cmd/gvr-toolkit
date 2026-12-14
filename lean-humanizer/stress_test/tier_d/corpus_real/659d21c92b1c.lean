import Mathlib.GroupTheory.OrderOfElement

open Function Fintype Nat Pointwise Subgroup Submonoid
open scoped Finset
variable {G H A α β : Type*}
section Monoid
variable [Monoid G] {a b x y : G} {n m : ℕ}
section IsOfFinOrder
end IsOfFinOrder
variable (x)
variable (n)
namespace Commute
variable {x}
end Commute
section PPrime
variable {x n} {p : ℕ} [hp : Fact p.Prime]
end PPrime
variable {x n} (hx : IsOfFinOrder x)
end Monoid
section CancelMonoid
variable [LeftCancelMonoid G] {x y : G} {a : G} {m n : ℕ}
end CancelMonoid
section RightCancelMonoid
variable [RightCancelMonoid G] {x y : G} {a : G} {m n : ℕ}
namespace RightCancelMonoid
end RightCancelMonoid
end RightCancelMonoid
section Group
variable [Group G] {x y : G} {i : ℤ}

theorem lhs_orderOf_dvd_iff_zpow_eq_one : (orderOf x : ℤ) ∣ i ↔ x ^ i = 1 := by
  rcases Int.eq_nat_or_neg i with ⟨i, rfl | rfl⟩
  · rw [Int.natCast_dvd_natCast, orderOf_dvd_iff_pow_eq_one, zpow_natCast]
  · rw [dvd_neg, Int.natCast_dvd_natCast, zpow_neg, inv_eq_one, zpow_natCast,
      orderOf_dvd_iff_pow_eq_one]

end Group
