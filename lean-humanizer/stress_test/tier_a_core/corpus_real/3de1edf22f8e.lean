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
namespace SameKeys
variable {β'}

theorem lhs_ordered_iff_pairwise_keys [Ord α] {t : Impl α β} :
    t.Ordered ↔ List.Pairwise (compare · · = .lt) (t.toListModel.map (·.fst)) := by
  simp [Ordered, List.pairwise_map]

end SameKeys
end Std.DTreeMap.Internal.Impl
