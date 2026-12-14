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
end Raw
namespace Raw₀

theorem lhs_isHashSelf_filterMapₘ [BEq α] [Hashable α] [ReflBEq α] [LawfulHashable α] {m : Raw₀ α β}
    {f : (a : α) → β a → Option (δ a)} (h : Raw.WFImp m.1) :
    IsHashSelf (m.filterMapₘ f).1.buckets := by
  refine h.buckets_hash_self.updateAllBuckets (fun l p hp => ?_)
  have hp := AssocList.toList_filterMap.mem_iff.1 hp
  simp only [mem_filterMap, Option.map_eq_some_iff] at hp
  obtain ⟨p, ⟨hkv, ⟨d, ⟨-, rfl⟩⟩⟩⟩ := hp
  exact containsKey_of_mem hkv

end Raw₀
end Std.DHashMap.Internal
