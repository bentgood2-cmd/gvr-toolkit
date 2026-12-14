import Mathlib.RingTheory.UniqueFactorizationDomain.NormalizedFactors

variable {α : Type*}
local infixl:50 " ~ᵤ " => Associated
namespace UniqueFactorizationMonoid
variable [CommMonoidWithZero α] [NormalizationMonoid α]
variable [UniqueFactorizationMonoid α]

theorem lhs_prod_normalizedFactors {a : α} (ane0 : a ≠ 0) :
    Associated (normalizedFactors a).prod a := by
  rw [normalizedFactors, factors, dite_eq_right ane0]
  refine Associated.trans ?_ (Classical.choose_spec (exists_prime_factors a ane0)).2
  rw [← Associates.mk_eq_mk_iff_associated, ← Associates.prod_mk, ← Associates.prod_mk,
    Multiset.map_map]
  congr 2
  ext
  rw [Function.comp_apply, Associates.mk_normalize]

end UniqueFactorizationMonoid
