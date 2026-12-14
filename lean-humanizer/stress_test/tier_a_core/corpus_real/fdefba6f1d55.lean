import Std.Data.DTreeMap.Internal.Balancing

set_option autoImplicit false
set_option linter.all true
universe u v w w'
variable {α : Type u} {β : α → Type v} {γ : α → Type w} {δ : Type w} {m : Type w → Type w'}
namespace Std.DTreeMap.Internal.Impl
section
open Lean.Parser.Tactic
end

theorem lhs_balanced_rotateL (k v l rs rk rv rl rr) (hl : l.Balanced)
    (hr : (Impl.inner rs rk rv rl rr).Balanced)
    (hlr : BalanceLErasePrecond l.size rs ∨ BalanceLErasePrecond rs l.size)
    (hh : rs > delta * l.size) :
    (rotateL k v l rk rv rl rr : Impl α β).Balanced := by
  fun_cases rotateL
  · exact balanced_singleL _ _ _ _ _ _ _ _ hl hr hlr hh ‹_›
  · tree_tac
  · exact balanced_doubleL k v _ _ _ _ _ _ _ _ _ _ hl hr hlr hh ‹_›

end Std.DTreeMap.Internal.Impl
