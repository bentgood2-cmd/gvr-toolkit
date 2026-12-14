import Init.Data.Range.Polymorphic.UpwardEnumerable

namespace Std.PRange

theorem UpwardEnumerable.lhs_lt_succ_iff {α : Type u} [UpwardEnumerable α]
    [LawfulUpwardEnumerable α] [InfinitelyUpwardEnumerable α] [LinearlyUpwardEnumerable α] {a b : α} :
    UpwardEnumerable.LT a (succ b) ↔ UpwardEnumerable.LE a b := by
  constructor
  · rintro ⟨n, hn⟩
    rw [succMany?_eq_some_iff_succMany, succMany_succ, succ_inj,
      ← succMany?_eq_some_iff_succMany] at hn
    exact ⟨n, hn⟩
  · rintro ⟨n, hn⟩
    rw [succMany?_eq_some_iff_succMany, ← succ_inj, ← succMany_succ,
      ← succMany?_eq_some_iff_succMany] at hn
    exact ⟨n, hn⟩

end Std.PRange
