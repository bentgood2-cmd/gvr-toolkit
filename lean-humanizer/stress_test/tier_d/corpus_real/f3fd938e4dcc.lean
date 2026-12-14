import Mathlib.Combinatorics.Matroid.Minor.Restrict

open Set
namespace Matroid
variable {α : Type*} {M : Matroid α} {R I X Y : Set α}
section restrict

theorem lhs_isBasis_restrict_iff (hR : R ⊆ M.E := by aesop_mat) :
    (M ↾ R).IsBasis I X ↔ M.IsBasis I X ∧ X ⊆ R := by
  rw [isBasis_restrict_iff', and_congr_left_iff]
  intro hXR
  rw [← isBasis'_iff_isBasis_inter_ground, isBasis'_iff_isBasis]

end restrict
end Matroid
