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

theorem lhs_containsThenInsert_fst_eq_containsₘ [Ord α] [TransOrd α] [BEq α] [LawfulBEqOrd α]
    (t : Impl α β) (htb : t.Balanced) (ho : t.Ordered) (a : α) (b : β a) :
    (t.containsThenInsert a b htb).1 = t.containsₘ a := by
  simp [containsThenInsert, size_containsThenInsert_eq_size, size_eq_length, htb,
    SizedBalancedTree.balanced_impl _, toListModel_insert htb ho |>.length_eq, length_insertEntry]
  simp [containsₘ_eq_containsKey ho]
  split <;> simp_all

end Std.DTreeMap.Internal.Impl
