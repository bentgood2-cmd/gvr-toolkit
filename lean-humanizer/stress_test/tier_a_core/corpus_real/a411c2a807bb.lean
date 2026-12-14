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

theorem lhs_filter_eq_filter_b [Ord α] {t : Impl α β} {h} {f : (a : α) → β a → Bool} :
    (t.filter f h).impl = t.filter! f := by
  induction t with
  | leaf => rfl
  | inner sz k v l r ihl ihr =>
    simp only [filter!, filter]
    split
    · simp only [ihl, ihr, link2_eq_link2!]
    · simp only [ihl, ihr, link_eq_link!]

end Std.DTreeMap.Internal.Impl
