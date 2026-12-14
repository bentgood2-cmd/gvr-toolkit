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

theorem lhs_toListModel_insertManyIfNew_impl {_ : Ord α} [BEq α] [LawfulBEqOrd α] [TransOrd α]
    {t₁ : Impl α β} (h₁ : t₁.WF) {t₂ : Impl α β} :
    List.Perm (t₁.insertManyIfNew t₂ h₁.balanced).val.toListModel (t₁.toListModel.insertListIfNew t₂.toListModel) := by
  rw [insertManyIfNew_eq_foldl_impl]
  rw [foldl_eq_foldl]
  induction t₂.toListModel generalizing t₁ with
  | nil => rfl
  | cons e es ih =>
    simp only [insertListIfNew, List.foldl_cons]
    apply List.Perm.trans (@ih (t₁.insertIfNew! e.1 e.2) (h₁.insertIfNew!))
    apply insertListIfNew_perm_of_perm_first
    . apply toListModel_insertIfNew!
      . exact h₁.balanced
      . exact h₁.ordered
    . apply h₁.insertIfNew!.ordered.distinctKeys

end Std.DTreeMap.Internal.Impl
