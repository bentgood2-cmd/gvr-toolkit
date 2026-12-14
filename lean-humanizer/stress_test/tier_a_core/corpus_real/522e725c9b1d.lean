import Std.Data.DHashMap.Internal.WF

open Std.Internal.List
open Std.Internal
set_option linter.missingDocs true
set_option autoImplicit false
universe u v w w'
variable {α : Type u} {β : α → Type v} {γ : Type w} {δ : α → Type w}
open List
namespace Std.DHashMap.Internal
namespace Raw
end Raw
namespace Raw₀
section
variable {β : Type v}
end
namespace Const
variable {β : Type v}
end Const
namespace Const
variable {β : Type v} {m : Raw₀ α (fun _ => β)}
end Const

theorem lhs_toListModel_eraseListₘ [BEq α] [Hashable α] [EquivBEq α] [LawfulHashable α]
    {m : Raw₀ α β} {l : List α} (h : Raw.WFImp m.1) :
    Perm (toListModel (eraseListₘ m l).1.buckets)
      (List.eraseList (toListModel m.1.buckets) l) := by
  induction l generalizing m with
  | nil =>
    simp [eraseListₘ, List.eraseList]
  | cons hd tl ih =>
    simp only [eraseListₘ, List.eraseList]
    apply Perm.trans (ih (wfImp_erase h))
    apply List.eraseList_perm_of_perm_first (toListModel_erase h) (wfImp_erase h).distinct

end Raw₀
end Std.DHashMap.Internal
