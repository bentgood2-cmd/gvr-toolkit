import Init.Data.String.Lemmas.Basic

namespace String
section Iterate

theorem lhs_sliceFrom_slice {s : String} {p₁ p₂ h p} :
    (s.slice p₁ p₂ h).sliceFrom p = s.slice (Pos.ofSlice p) p₂ Pos.ofSlice_le := by
  ext <;> simp

end Iterate
end String
