import Mathlib.GroupTheory.CommutingProbability

noncomputable section
open Fintype
variable (M : Type*) [Mul M]
variable [Finite M]
variable {M}
variable (G : Type*) [Group G]
variable {G}
variable [Finite G] (H : Subgroup G)
variable (G)
namespace DihedralGroup

theorem lhs_reciprocalFactors_odd {n : ℕ} (h1 : n ≠ 1) (h2 : Odd n) :
    reciprocalFactors n = n % 4 * n :: reciprocalFactors (n / 4 + 1) := by
  have h0 : n ≠ 0 := by
    rintro rfl
    simp [← Nat.not_even_iff_odd] at h2
  rw [reciprocalFactors, dite_eq_right h0, dite_eq_right h1,
    ite_eq_right (Nat.not_even_iff_odd.2 h2)]

end DihedralGroup
end
