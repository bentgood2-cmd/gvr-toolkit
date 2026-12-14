import Init.Data.Int.Compare

namespace Int

theorem lhs_isLE_compare {a b : Int} :
    (compare a b).isLE ↔ a ≤ b := by
  simp only [Int.compare_eq_ite_le]
  repeat' split <;> simp_all

end Int
