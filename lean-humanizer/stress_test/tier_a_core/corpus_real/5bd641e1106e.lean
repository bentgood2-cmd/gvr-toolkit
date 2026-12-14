import Init.Data.String.Lemmas.Pattern.TakeDrop.Basic

open String.Slice Pattern Model
namespace String
namespace Slice

theorem lhs_isSome_skipPrefix_q {ρ : Type} {pat : ρ} [ForwardPattern pat] [LawfulForwardPattern pat] {s : Slice} :
    (s.skipPrefix? pat).isSome = s.startsWith pat := by
  rw [startsWith_eq_forwardPatternStartsWith, skipPrefix?, LawfulForwardPattern.startsWith_eq]

end Slice
end String
