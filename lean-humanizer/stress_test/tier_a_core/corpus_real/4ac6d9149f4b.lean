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

theorem lhs_insert_eq_insert_b [Ord α] {k : α} {v : β k} {l : Impl α β} {h} :
    (insert k v l h).impl = insert! k v l := by
  induction l, h using insert.induct k v <;>
    simp_all [insert, insert!, balanceL_eq_balanceL!, balanceR_eq_balanceR!]

end Impl
end Std.DTreeMap.Internal
