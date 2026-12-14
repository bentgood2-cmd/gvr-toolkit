import Init.Grind.Ordered.Ring

open Std
namespace Lean.Grind
namespace OrderedRing
variable {R : Type u} [Ring R]
section Preorder
variable [LE R] [LT R] [LawfulOrderLT R] [IsPreorder R] [OrderedRing R]
attribute [local instance] Semiring.natCast Ring.intCast

theorem lhs_lt_of_intCast_lt_intCast (a b : Int) : (a : R) < (b : R) → a < b := by
  intro h
  replace h := OrderedAdd.sub_pos_iff.mpr h
  rw [← Ring.intCast_sub] at h
  suffices 0 < b - a by omega
  revert h
  generalize b - a = x
  cases x <;> simp [Ring.intCast_natCast, Int.negSucc_eq, Ring.intCast_neg, Ring.intCast_add]
  next => intro h; rw [← Semiring.natCast_zero] at h; exact lt_of_natCast_lt_natCast _ _ h
  next =>
    intro h
    replace h := OrderedAdd.neg_pos_iff.mp h
    rw [Ring.intCast_one, ← Semiring.natCast_one, ← Semiring.natCast_add, ← Semiring.natCast_zero] at h
    replace h := lt_of_natCast_lt_natCast _ _ h
    omega

end Preorder
end OrderedRing
end Lean.Grind
