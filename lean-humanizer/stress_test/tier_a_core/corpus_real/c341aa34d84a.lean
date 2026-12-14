import Init.Data.Range.Polymorphic.Lemmas

namespace Std
open Std.PRange Std.Iterators
variable {α : Type u}
namespace Rcc
variable {r : Rcc α}
end Rcc
namespace Rco
variable {r : Rco α}
end Rco
namespace Rci
variable {r : Rci α}

theorem lhs_succ_mem_succ_succ_iff [LE α] [UpwardEnumerable α]
    [LinearlyUpwardEnumerable α] [LawfulUpwardEnumerableLE α]
    [InfinitelyUpwardEnumerable α] [Rxi.IsAlwaysFinite α] [LawfulUpwardEnumerable α] {lo a : α} :
    (succ a ∈ (succ lo)...*) ↔ a ∈ lo...* := by
  simp [mem_succ_iff, UpwardEnumerable.succ_inj]

end Rci
end Std
