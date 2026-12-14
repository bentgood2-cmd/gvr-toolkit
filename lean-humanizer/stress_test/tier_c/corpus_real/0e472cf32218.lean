import Mathlib.LinearAlgebra.UnitaryGroup

universe u v
namespace Matrix
open LinearMap Matrix
section
variable {m n R : Type*}
variable [DecidableEq m] [DecidableEq n] [Fintype m] [Fintype n] [Semiring R] [StarRing R]
end
section
variable (n : Type u) [DecidableEq n] [Fintype n]
variable (α : Type v) [CommRing α] [StarRing α]
end
variable {n : Type u} [DecidableEq n] [Fintype n]
variable {α : Type v} [CommRing α] [StarRing α] {A : Matrix n n α}

theorem lhs_mem_unitaryGroup_iff : A ∈ Matrix.unitaryGroup n α ↔ A * star A = 1 := by
  refine ⟨And.right, fun hA => ⟨?_, hA⟩⟩
  simpa only [mul_eq_one_comm] using hA

end Matrix
