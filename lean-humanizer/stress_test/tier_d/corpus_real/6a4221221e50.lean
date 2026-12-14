import Mathlib.NumberTheory.LegendreSymbol.QuadraticReciprocity

open Nat
section Values
variable {p : ℕ} [Fact p.Prime]
open ZMod
namespace legendreSym
end legendreSym
namespace ZMod
end ZMod
end Values
section Reciprocity
variable {p q : ℕ} [Fact p.Prime] [Fact q.Prime]
namespace legendreSym
open ZMod

theorem lhs_quadratic_reciprocity_three_mod_four (hp : p % 4 = 3) (hq : q % 4 = 3) :
    legendreSym q p = -legendreSym p q := by
  let nop := @neg_one_pow_div_two_of_three_mod_four
  rw [quadratic_reciprocity', pow_mul, nop hp, nop hq, neg_one_mul] <;>
  rwa [← Prime.mod_two_eq_one_iff_ne_two Fact.out, odd_of_mod_four_eq_three]

end legendreSym
end Reciprocity
