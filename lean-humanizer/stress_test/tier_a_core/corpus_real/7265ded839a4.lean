import Init.Grind.Ordered.Field

open Std
namespace Lean.Grind
namespace Field.IsOrdered
variable {R : Type u} [Field R] [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R]
open OrderedAdd
open OrderedRing

theorem lhs_mul_inv_lt_iff_lt_mul (a c : R) {b : R} (h : 0 < b) : a * b⁻¹ < c ↔ a < c * b := by
  simpa [Field.inv_inv] using (lt_mul_inv_iff_mul_lt a c (inv_pos_iff.mpr h)).symm

end Field.IsOrdered
end Lean.Grind
