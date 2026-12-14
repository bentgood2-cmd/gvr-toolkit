import Init.Data.String.Lemmas.Iterate

set_option doc.verso true
namespace String
namespace Slice

theorem Pos.Splits.lhs_mem_toList_right_iff {s : Slice} {pos : s.Pos} {t u : String} {c : Char}
    (hs : pos.Splits t u) :
    c ∈ u.toList ↔ ∃ pos', ∃ (_ : pos ≤ pos') (h : pos' ≠ s.endPos), pos'.get h = c := by
  rw [hs.eq_right pos.splits, mem_toList_copy_iff_exists_get]
  refine ⟨?_, ?_⟩
  · rintro ⟨p, hp, hpget⟩
    exact ⟨Pos.ofSliceFrom p, Pos.le_ofSliceFrom,
      fun h => hp (Pos.ofSliceFrom_inj.mp (h.trans (Pos.ofSliceFrom_endPos (pos := pos)).symm)),
      by rwa [Pos.get_eq_get_ofSliceFrom] at hpget⟩
  · rintro ⟨pos', hle, hne, hget⟩
    exact ⟨pos.sliceFrom pos' hle,
      fun h => hne (by simpa using congrArg Pos.ofSliceFrom h),
      by rw [Pos.get_eq_get_ofSliceFrom]; simpa using hget⟩

end Slice
end String
