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
end Raw₀
namespace Raw

theorem WF.lhs_out [BEq α] [Hashable α] [i₁ : EquivBEq α] [i₂ : LawfulHashable α] {m : Raw α β}
    (h : m.WF) : Raw.WFImp m := by
  induction h generalizing i₁ i₂ with
  | wf _ h => apply h
  | emptyWithCapacity₀ => exact Raw₀.wfImp_emptyWithCapacity
  | insert₀ _ h => exact Raw₀.wfImp_insert (by apply h)
  | containsThenInsert₀ _ h => exact Raw₀.wfImp_containsThenInsert (by apply h)
  | containsThenInsertIfNew₀ _ h => exact Raw₀.wfImp_containsThenInsertIfNew (by apply h)
  | erase₀ _ h => exact Raw₀.wfImp_erase (by apply h)
  | insertIfNew₀ _ h => exact Raw₀.wfImp_insertIfNew (by apply h)
  | getThenInsertIfNew?₀ _ h => exact Raw₀.wfImp_getThenInsertIfNew? (by apply h)
  | filter₀ _ h => exact Raw₀.wfImp_filter (by apply h)
  | constGetThenInsertIfNew?₀ _ h => exact Raw₀.Const.wfImp_getThenInsertIfNew? (by apply h)
  | modify₀ _ h => exact Raw₀.wfImp_modify (by apply h)
  | constModify₀ _ h => exact Raw₀.Const.wfImp_modify (by apply h)
  | alter₀ _ h => exact Raw₀.wfImp_alter (by apply h)
  | constAlter₀ _ h => exact Raw₀.Const.wfImp_alter (by apply h)
  | inter₀ _ _ h _  => exact Raw₀.wfImp_inter (by apply h)

end Raw
end Std.DHashMap.Internal
