import Mathlib.Algebra.Group.ModEq

namespace AddCommGroup
section AddCommMonoid
variable {M : Type*} [AddCommMonoid M] {a b c d p : M}
namespace ModEq
end ModEq
end AddCommMonoid
section AddCancelCommMonoid
variable {M : Type*} [AddCancelCommMonoid M] {a b c d p : M}
namespace ModEq

theorem lhs_add_iff_right (h : c ≡ d [PMOD p]) :
    a + c ≡ b + d [PMOD p] ↔ a ≡ b [PMOD p] := by
  simpa only [add_comm c, add_comm d] using h.add_iff_left

end ModEq
end AddCancelCommMonoid
end AddCommGroup
