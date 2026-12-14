import Std.Data.DTreeMap.Internal.WF.Lemmas

set_option autoImplicit false
set_option linter.all true
universe u v w w'
variable {α : Type u} {β : α → Type v} {γ : α → Type w} {δ : Type w}
namespace Std.DTreeMap.Internal.Impl
open Std.Internal
open Std.Internal.List
namespace Const
variable {β : Type v}
end Const
namespace Const
variable {β : Type v}
end Const

theorem WF.lhs_ordered [Ord α] [TransOrd α] {l : Impl α β} (h : WF l) : l.Ordered := by
  induction h
  next h => exact h
  · exact ordered_empty
  · exact ordered_insert ‹_› ‹_›
  · exact ordered_insertIfNew ‹_› ‹_›
  · exact ordered_erase ‹_› ‹_›
  · exact ordered_alter ‹_› ‹_›
  · exact Const.ordered_alter ‹_› ‹_›
  · exact ordered_modify (WF.balanced ‹_›) ‹_›
  · exact Const.ordered_modify (WF.balanced ‹_›) ‹_›
  · exact ordered_containsThenInsert ‹_› ‹_›
  · exact ordered_containsThenInsertIfNew ‹_› ‹_›
  · exact ordered_filter ‹_›
  · exact ordered_mergeWith ‹_› ‹_›
  · exact Const.ordered_mergeWith ‹_› ‹_›
  · exact ordered_inter ‹_› ‹_›

end Std.DTreeMap.Internal.Impl
