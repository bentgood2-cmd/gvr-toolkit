import Init.Data.String.Basic

universe u
section
end
namespace String

theorem Slice.Pos.lhs_sliceFrom_ofSliceFrom {s : Slice} {p₀ : s.Pos} {p : (s.sliceFrom p₀).Pos} :
    p₀.sliceFrom (Slice.Pos.ofSliceFrom p) Slice.Pos.le_ofSliceFrom = p := by
  simp [← Slice.Pos.ofSliceFrom_inj]

end String
