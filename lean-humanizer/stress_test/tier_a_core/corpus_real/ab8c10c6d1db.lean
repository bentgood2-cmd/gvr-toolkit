import Init.Data.String.Lemmas.FindPos

namespace String
namespace Slice

theorem Pos.lhs_ofSliceTo_prev {s : Slice} {p₀ : s.Pos} {p : (s.sliceTo p₀).Pos} {h} :
    Pos.ofSliceTo (p.prev h) = (Pos.ofSliceTo p).prev (by simpa [← Pos.ofSliceTo_inj] using h) := by
  rw [eq_comm, Pos.prev_eq_iff]
  simp only [Pos.ofSliceTo_lt_ofSliceTo_iff, Pos.le_ofSliceTo_iff]
  simp [Pos.lt_ofSliceTo_iff]

end Slice
end String
