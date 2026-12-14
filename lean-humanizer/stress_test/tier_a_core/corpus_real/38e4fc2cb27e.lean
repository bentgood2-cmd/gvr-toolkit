import Init.Data.Range.Polymorphic.UpwardEnumerable

namespace Std.PRange

theorem UpwardEnumerable.lhs_succMany_zero {α : Type u} [UpwardEnumerable α]
    [LawfulUpwardEnumerable α] [InfinitelyUpwardEnumerable α] {a : α} :
    succMany 0 a = a := by
  simp [succMany, succMany?_zero]

end Std.PRange
