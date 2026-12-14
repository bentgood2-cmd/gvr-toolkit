import Mathlib.RingTheory.UniqueFactorizationDomain.FactorSet

variable {α : Type*}
local infixl:50 " ~ᵤ " => Associated
namespace Associates
open UniqueFactorizationMonoid Associated Multiset
variable [CommMonoidWithZero α]
attribute [local instance] Associated.setoid
section count
variable [DecidableEq (Associates α)]
variable [∀ p : Associates α, Decidable (Irreducible p)] {p : Associates α}
end count
section Mem
end Mem
variable [UniqueFactorizationMonoid α]
section count
variable [DecidableEq (Associates α)] [∀ p : Associates α, Decidable (Irreducible p)]
end count
section count
variable [DecidableEq (Associates α)] [∀ p : Associates α, Decidable (Irreducible p)]

theorem lhs_count_pow [Nontrivial α] {a : Associates α} (ha : a ≠ 0)
    {p : Associates α} (hp : Irreducible p) (k : ℕ) :
    count p (a ^ k).factors = k * count p a.factors := by
  induction k with
  | zero => rw [pow_zero, factors_one, zero_mul, count_zero hp]
  | succ n h => rw [pow_succ', count_mul ha (pow_ne_zero _ ha) hp, h]; ring

end count
end Associates
