import Init.Data.String.Lemmas.Pattern.TakeDrop.Basic

open String.Slice Pattern Model
namespace String
namespace Slice

theorem lhs_takeEndWhile_takeEndWhile {ρ : Type} {pat : ρ} [PatternModel pat] [BackwardPattern pat]
    [LawfulBackwardPatternModel pat] {s : Slice} : (s.takeEndWhile pat).takeEndWhile pat = s.takeEndWhile pat := by
  simp

end Slice
end String
