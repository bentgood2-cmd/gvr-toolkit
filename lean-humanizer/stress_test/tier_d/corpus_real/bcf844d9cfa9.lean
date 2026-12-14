import Mathlib.Order.Interval.Set.Fin

open Function Set
namespace Fin
variable {m n : ℕ}

theorem lhs_image_natAdd_Ici (m) (i : Fin n) : natAdd m '' Ici i = Ici (natAdd m i) := by
  rw [← preimage_natAdd_Ici_natAdd, image_preimage_eq_of_subset]
  rw [range_natAdd]
  exact fun j hj ↦ Nat.le_trans (le_coe_natAdd ..) hj

end Fin
