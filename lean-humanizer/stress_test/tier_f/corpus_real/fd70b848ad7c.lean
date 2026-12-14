import Mathlib.Data.Rat.Cast.Defs

variable {F α β : Type*}
namespace NNRat
variable [DivisionSemiring α] {q r : ℚ≥0}
end NNRat
namespace Rat
variable [DivisionRing α] {p q : ℚ}

theorem lhs_cast_sub_of_ne_zero (hp : (p.den : α) ≠ 0) (hq : (q.den : α) ≠ 0) :
    ↑(p - q) = (p - q : α) := by simp [sub_eq_add_neg, cast_add_of_ne_zero, hp, hq]

end Rat
