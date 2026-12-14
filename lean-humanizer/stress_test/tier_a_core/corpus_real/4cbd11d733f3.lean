import Std.Data.DHashMap.Internal.RawLemmas

set_option linter.missingDocs true
set_option autoImplicit false
open Std.Internal.List
open Std.Internal
universe u v w w'
variable {α : Type u} {β : α → Type v}
namespace Std.DHashMap.Internal
section empty
variable [BEq α] [Hashable α]
end empty
namespace Raw₀
variable (m : Raw₀ α β)
variable [BEq α] [Hashable α]
open Lean
namespace Const
variable {β : Type v} (m : Raw₀ α (fun _ => β)) (h : m.1.WF)
end Const
namespace Const
variable {β : Type v} (m : Raw₀ α (fun _ => β)) (h : m.1.WF)
end Const
namespace Const
variable {β : Type v} (m : Raw₀ α (fun _ => β)) (h : m.1.WF)
end Const
namespace Const
variable {β : Type v} (m : Raw₀ α (fun _ => β)) (h : m.1.WF)
end Const

theorem lhs_getKeyD_eq_fallback [EquivBEq α] [LawfulHashable α] (h : m.1.WF) {a fallback : α} :
    m.contains a = false → m.getKeyD a fallback = fallback := by
  simp_to_model [contains, getKeyD] using List.getKeyD_eq_fallback

end Raw₀
end Std.DHashMap.Internal
