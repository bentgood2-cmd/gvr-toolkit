import Init.Data.Range.Polymorphic.UpwardEnumerable

namespace Std.PRange

theorem UpwardEnumerable.lhs_succ_le_iff {α : Type u} [UpwardEnumerable α]
    [LawfulUpwardEnumerable α] [InfinitelyUpwardEnumerable α] {a b : α} :
    UpwardEnumerable.LE (succ a) b ↔ UpwardEnumerable.LT a b := by
  constructor
  · rintro ⟨n, hn⟩
    rw [succMany?_eq_some_iff_succMany, ← succMany_add_one_eq_succMany_succ,
      ← succMany?_eq_some_iff_succMany] at hn
    exact ⟨n, hn⟩
  · rintro ⟨n, hn⟩
    rw [succMany?_eq_some_iff_succMany, succMany_add_one_eq_succMany_succ,
      ← succMany?_eq_some_iff_succMany] at hn
    exact ⟨n, hn⟩

end Std.PRange
