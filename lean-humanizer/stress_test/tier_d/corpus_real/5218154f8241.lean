import Mathlib.Algebra.Homology.ShortComplex.SnakeLemma

namespace CategoryTheory
open Category Limits Preadditive
variable (C : Type*) [Category* C] [Abelian C]
namespace ShortComplex
namespace SnakeInput
variable {C}
variable (S : SnakeInput C)

theorem lhs_w₀₂_τ₁ : S.v₀₁.τ₁ ≫ S.v₁₂.τ₁ = 0 := by
  rw [← comp_τ₁, S.w₀₂, zero_τ₁]

end SnakeInput
end ShortComplex
end CategoryTheory
