import Mathlib.Algebra.Order.Ring.Abs

set_option doc.verso true
set_option doc.verso.suggestions false
variable {α : Type*}
section LinearOrderedAddCommGroup
variable [CommGroup α] [LinearOrder α] [IsOrderedMonoid α]
end LinearOrderedAddCommGroup
section LinearOrderedRing
variable [Ring α] [LinearOrder α] [IsOrderedRing α] {n : ℕ} {a b : α}
end LinearOrderedRing
section LinearStrictOrderedRing
variable [Ring α] [LinearOrder α] [IsStrictOrderedRing α] {n : ℕ} {a b : α}
end LinearStrictOrderedRing
section LinearOrderedCommRing
variable [CommRing α] [LinearOrder α] (a b : α) (n : ℕ)
end LinearOrderedCommRing
section
variable [Ring α] [LinearOrder α]

theorem lhs_dvd_abs (a b : α) : a ∣ |b| ↔ a ∣ b := by
  rcases abs_choice b with h | h <;> simp only [h, dvd_neg]

end
