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

theorem lhs_minEntryD_eq_getD_minEntry_q {l : Impl α β} {fallback : (a : α) × β a} :
    l.minEntryD fallback = l.minEntry?.getD fallback := by
  induction l using minEntry?.induct_unfolding <;> simp only [minEntryD] <;> trivial

end Impl
end Std.DTreeMap.Internal
