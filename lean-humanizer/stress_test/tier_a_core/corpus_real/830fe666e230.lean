import Std.Data.DTreeMap.Internal.Model

set_option autoImplicit false
set_option linter.all true
universe u v w
variable {α : Type u} {β : α → Type v} {γ : α → Type w} {δ : Type w}
namespace Std.DTreeMap.Internal
open Std.Internal (IsStrictCut)
namespace Impl
open ExplorationStep
namespace Const
variable {β : Type v}
end Const
namespace Const
variable {β : Type v}
end Const

theorem lhs_minView_tree_impl_eq_minView_b {k : α} {v : β k} {l r : Impl α β} {hl hr hlr} :
    (minView k v l r hl hr hlr).tree.impl = (minView! k v l r).tree := by
  induction k, v, l, r, hl, hr, hlr using minView.induct <;>
    simp_all [minView, minView!, balanceRErase_eq_balanceR!]

end Impl
end Std.DTreeMap.Internal
