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
end SameKeys
namespace Const
variable {β : Type v}
end Const

theorem lhs_minKey_q_eq_minKey_q {_ : Ord α} [TransOrd α] {l : Impl α β} (hlo : l.Ordered) :
    l.minKey? = List.minKey? l.toListModel := by
  simp only [minKey?_eq_minEntry?_map_fst, minEntry?_eq_minEntry? hlo, List.minKey?]

end Std.DTreeMap.Internal.Impl
