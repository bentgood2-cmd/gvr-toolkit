import Mathlib.RingTheory.Radical.Basic

namespace UniqueFactorizationMonoid
variable {M : Type*} [CommMonoidWithZero M] [NormalizationMonoid M]
  [UniqueFactorizationMonoid M] {a b u : M}

theorem lhs_mem_primeFactors : a ∈ primeFactors b ↔ a ∈ normalizedFactors b := by
  simp only [primeFactors, Multiset.mem_toFinset]

end UniqueFactorizationMonoid
