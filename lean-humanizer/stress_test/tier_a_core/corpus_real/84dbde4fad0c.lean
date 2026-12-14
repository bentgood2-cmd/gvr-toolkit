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

theorem lhs_forM_eq_forM {t : Impl α β} {m : Type w → Type w'} [Monad m] [LawfulMonad m]
    {f : (a : α) → β a → m PUnit} :
    t.forM f = t.toListModel.forM (fun a => f a.1 a.2) := by
  simp only [Impl.forM, foldlM_eq_foldlM_toListModel]
  induction t.toListModel with
  | nil => rfl
  | cons e es ih => simp [ih]

end Std.DTreeMap.Internal.Impl
