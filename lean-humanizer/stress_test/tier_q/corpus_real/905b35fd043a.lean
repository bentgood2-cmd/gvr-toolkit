import Mathlib.Analysis.InnerProductSpace.GramMatrix

open RCLike Real Matrix
open scoped InnerProductSpace ComplexOrder ComplexConjugate
variable {E n α 𝕜 : Type*}
namespace Matrix
variable [RCLike 𝕜]
section SemiInnerProductSpace
variable [SeminormedAddCommGroup E] [InnerProductSpace 𝕜 E]
end SemiInnerProductSpace
section NormedInnerProductSpace
variable [NormedAddCommGroup E] [InnerProductSpace 𝕜 E]

theorem lhs_det_gram_ne_zero_iff_linearIndependent [Fintype n] [DecidableEq n] {v : n → E} :
    (gram 𝕜 v).det ≠ 0 ↔ LinearIndependent 𝕜 v := by
  rw [← posDef_gram_iff_linearIndependent, (posSemidef_gram 𝕜 v).posDef_iff_det_ne_zero]

end NormedInnerProductSpace
end Matrix
