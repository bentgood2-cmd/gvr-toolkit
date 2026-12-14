import Std.Data.DHashMap.Raw

set_option linter.missingDocs true
set_option autoImplicit false
universe u v w w'
variable {α : Type u} {β : α → Type v} {δ : Type w} {m : Type w → Type w'} [Monad m]
namespace Std
open DHashMap.Internal DHashMap.Internal.List
namespace DHashMap
namespace Raw
section
variable {β : Type v}
end
namespace Internal
end Internal
namespace Const
variable {β : Type v}
end Const
section Unverified
end Unverified
section WF

theorem WF.lhs_insert [BEq α] [Hashable α] {m : Raw α β} {a : α} {b : β a} (h : m.WF) :
    (m.insert a b).WF := by
  simpa [Raw.insert, h.size_buckets_pos] using .insert₀ h

end WF
end Raw
end DHashMap
end Std
