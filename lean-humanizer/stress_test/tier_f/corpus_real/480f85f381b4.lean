import Mathlib.Algebra.Group.Torsion

open Function
variable {M G : Type*}
section Monoid
variable [Monoid M]
section IsMulTorsionFree
variable [IsMulTorsionFree M] {n : ℕ} {a b : M}
end IsMulTorsionFree
section HasUniqueRoots
variable [HasUniqueRoots M] {n : ℕ} {a b : M}
end HasUniqueRoots
end Monoid
section CancelMonoid
variable [CancelMonoid M] [IsMulTorsionFree M] {a : M}
end CancelMonoid
section Group
variable [Group G] {n : ℤ} {a b : G}
section IsMulTorsionFree
variable [IsMulTorsionFree G]

theorem IsMulTorsionFree.lhs_zpow_eq_one_iff : a ^ n = 1 ↔ a = 1 ∨ n = 0 := by
  obtain rfl | hn := eq_or_ne n 0 <;> simp [zpow_eq_one_iff_left, *]

end IsMulTorsionFree
end Group
