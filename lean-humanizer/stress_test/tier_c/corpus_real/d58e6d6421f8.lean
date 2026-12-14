import Mathlib.Algebra.Ring.Parity

set_option doc.verso true
set_option doc.verso.suggestions false
variable {F α β : Type*}
section Monoid
variable [Monoid α] [HasDistribNeg α] {n : ℕ} {a : α}
end Monoid
section AddMonoidWithOne
variable [AddMonoidWithOne α]
end AddMonoidWithOne
section Distrib
variable [Add α] [Mul α] {a : α}
end Distrib
section Semiring
variable [Semiring α] [Semiring β] {a b : α} {n : ℕ}
end Semiring
section Ring
variable [Ring α]
end Ring
section Monoid
variable [Monoid α]
variable [HasDistribNeg α] {n : ℕ}
end Monoid
section Ring
variable [Ring α] {a b : α}
end Ring
namespace Nat
variable {m n : ℕ}

theorem lhs_not_even_bit1 (n : ℕ) : ¬Even (2 * n + 1) := by simp [parity_simps]

end Nat
