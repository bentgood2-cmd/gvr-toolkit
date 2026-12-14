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

theorem lhs_balanceL_b_pair_congr {k : α} {v : β k} {k' : α} {v' : β k'}
    (h : (⟨k, v⟩ : (a : α) × β a) = ⟨k', v'⟩) {l l' r r' : Impl α β}
    (hl : l = l') (hr : r = r') :
    balanceL! k v l r = balanceL! k' v' l' r' := by
  cases h; cases hl; cases hr; rfl

end Impl
end Std.DTreeMap.Internal
