import Mathlib.Data.Nat.Cast.Basic

variable {α β : Type*}
namespace Nat
section NonAssocSemiring
variable [NonAssocSemiring α]

theorem lhs_cast_mul (m n : ℕ) : ((m * n : ℕ) : α) = m * n := by
  induction n <;> simp [mul_add, *]

end NonAssocSemiring
end Nat
