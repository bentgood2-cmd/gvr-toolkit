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
end Rci
namespace Roc
variable {r : Roc α}
end Roc
namespace Roo
variable {r : Roo α}
end Roo
namespace Roi
variable {r : Roi α}
end Roi
namespace Ric
variable {r : Ric α}
end Ric
namespace Rio
variable {r : Rio α}
end Rio
namespace Rii
variable {r : Rii α}

theorem lhs_pairwise_toList_upwardEnumerableLt [Least? α]
    [UpwardEnumerable α] [LawfulUpwardEnumerable α]
    [LawfulUpwardEnumerableLeast? α] [Rxi.IsAlwaysFinite α] :
    r.toList.Pairwise (fun a b => UpwardEnumerable.LT a b) := by
  letI : LE α := ⟨UpwardEnumerable.LE⟩
  haveI : LawfulUpwardEnumerableLE α := ⟨fun _ _ => Iff.rfl⟩
  simp only [toList_eq_match_rci]
  split
  · simp
  · exact Rci.pairwise_toList_upwardEnumerableLt

end Rii
end Std
