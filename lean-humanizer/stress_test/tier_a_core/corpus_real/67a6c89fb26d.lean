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

theorem lhs_wfImp_modify [BEq α] [Hashable α] [LawfulBEq α] {m : Raw₀ α β} (h : Raw.WFImp m.1) {a : α}
    {f : β a → β a} : Raw.WFImp (m.modify a f).1 := by
  rw [modify_eq_modifyₘ]
  exact wfImp_alterₘ h

end Raw₀
end Std.DHashMap.Internal
