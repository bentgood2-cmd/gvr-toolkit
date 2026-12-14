import Mathlib.LinearAlgebra.Matrix.ConjTranspose

universe u u' v w
variable {l m n o : Type*}
variable {R : Type*} {α : Type v} {β : Type w}
namespace Matrix
section Diagonal
variable [DecidableEq n]
end Diagonal
section Diag
end Diag
section DotProduct
variable [Fintype m] [Fintype n]
section StarRing
variable [NonUnitalSemiring α] [StarRing α] (v w : m → α)

theorem lhs_star_dotProduct_star : star v ⬝ᵥ star w = star (w ⬝ᵥ v) := by simp [dotProduct]

end StarRing
end DotProduct
end Matrix
