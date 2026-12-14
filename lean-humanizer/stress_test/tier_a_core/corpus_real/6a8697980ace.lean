import Std.Data.DTreeMap.Internal.WF.Defs

set_option autoImplicit false
set_option linter.all true
universe u v w w'
variable {α : Type u} {β : α → Type v} {γ : α → Type w} {δ : Type w} {m : Type w → Type w'}
namespace Std.DTreeMap.Internal
namespace Impl

theorem WF.lhs_balanced [Ord α] {t : Impl α β} (h : WF t) : t.Balanced := by
  induction h <;> (try apply SizedBalancedTree.balanced_impl) <;> try apply BalancedTree.balanced_impl
  case wf htb hto => exact htb
  case empty => exact balanced_empty
  case modify ih => exact balanced_modify ih
  case constModify ih => exact Const.balanced_modify ih
  case inter ih => exact balanced_inter ih

end Impl
end Std.DTreeMap.Internal
