import Std.Data.DTreeMap.Slice

namespace Std.DTreeMap
open Std.Iterators

theorem lhs_toList_ric {α : Type u} {β : α → Type v}
    (cmp : α → α → Ordering := by exact compare) [TransCmp cmp]
    {t : DTreeMap α β cmp} {bound : α} : t[*...=bound].toList =
      t.toList.filter (fun e => (cmp e.fst bound).isLE) :=
  @Internal.toList_ric α β ⟨cmp⟩ _ t.inner (@t.wf.ordered α β ⟨cmp⟩ _) bound

end Std.DTreeMap
