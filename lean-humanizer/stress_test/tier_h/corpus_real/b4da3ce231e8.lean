import Mathlib.Analysis.Normed.Lp.Matrix

open Matrix ENNReal
variable {m n o R : Type*}
namespace Matrix
variable [Fintype n] [DecidableEq n] [CommRing R] (p q r : ℝ≥0∞)
open WithLp (toLp ofLp)

theorem lhs_toLpLin_mul [Fintype o] [DecidableEq o] (A : Matrix m n R) (B : Matrix n o R) :
    toLpLin p r (A * B) = toLpLin q r A ∘ₗ toLpLin p q B := by
  ext; simp

end Matrix
