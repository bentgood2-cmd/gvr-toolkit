import Init.Data.String.Lemmas.Pattern.Find.String

namespace String.Slice

theorem lhs_isInfix_toList_iff {t s : String} :
    t.toList <:+: s.toList ↔ ∃ s₁ s₂, s = s₁ ++ t ++ s₂ := by
  constructor
  · rintro ⟨l₁, l₂, h⟩
    exact ⟨.ofList l₁, .ofList l₂,
      String.toList_inj.mp (by simp [String.toList_append, h])⟩
  · rintro ⟨s₁, s₂, rfl⟩
    exact ⟨s₁.toList, s₂.toList, by simp [String.toList_append, List.append_assoc]⟩

end String.Slice
