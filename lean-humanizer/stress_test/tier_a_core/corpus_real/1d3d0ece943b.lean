import Std.Data.TreeSet.Slice

namespace Std.TreeSet
open Std.Iterators

theorem lhs_toList_ric {α : Type u}
    (cmp : α → α → Ordering := by exact compare) [TransCmp cmp]
    {t : TreeSet α cmp} {bound : α} : t[*...=bound].toList =
      t.toList.filter (fun e => (cmp e bound).isLE) :=
  @DTreeMap.Internal.Unit.toList_ric α ⟨cmp⟩ _ t.inner.inner.inner (@t.inner.inner.wf.ordered α (fun _ => Unit) ⟨cmp⟩ _) bound

end Std.TreeSet
