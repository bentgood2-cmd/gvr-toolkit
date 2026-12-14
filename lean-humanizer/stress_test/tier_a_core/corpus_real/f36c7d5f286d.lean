import Init.Data.ByteArray.Lemmas

namespace ByteArray

theorem lhs_extract_add_left {b : ByteArray} {i j : Nat} : b.extract (i + j) i = ByteArray.empty := by
  simp only [extract_eq_empty_iff]
  exact Nat.le_trans (Nat.min_le_left _ _) (by simp)

end ByteArray
