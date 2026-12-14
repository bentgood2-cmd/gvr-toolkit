import Std.Data.TreeMap.Raw.Slice

namespace Std.TreeMap.Raw
open Std.Iterators

theorem lhs_toList_rcc {α : Type u} {β : Type v} (cmp : α → α → Ordering := by exact compare)
    [TransCmp cmp] {t : Raw α β cmp} (wf : t.WF) {lowerBound upperBound : α} :
    t[lowerBound...=upperBound].toList =
      t.toList.filter (fun e => (cmp e.fst lowerBound).isGE ∧ (cmp e.fst upperBound).isLE) := by
  apply @DTreeMap.Internal.Const.toList_rcc _ _ ⟨cmp⟩ _ _
  · exact @wf.out.out.ordered _ _ ⟨cmp⟩ _

end Std.TreeMap.Raw
