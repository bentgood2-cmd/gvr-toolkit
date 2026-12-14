import Mathlib.Algebra.Group.Center

variable {M N : Type*} {S T : Set M}
namespace IsMulCentral
variable {a c : M} [Mul M] [Mul N]

theorem lhs_right_comm (h : IsMulCentral c) (a b) : a * b * c = a * c * b := by
  simp only [h.right_assoc, h.mid_assoc, (h.comm _).eq]

end IsMulCentral
