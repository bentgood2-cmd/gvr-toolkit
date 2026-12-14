import Std.Data.DHashMap.Internal.Model

set_option linter.missingDocs true
set_option autoImplicit false
universe u v w
variable {α : Type u} {β : α → Type v} {γ : Type w} {δ : α → Type w}
open List (Perm perm_append_comm_assoc)
namespace Std.DHashMap.Internal
open Std.DHashMap.Internal.List
open Std.Internal.List
open Std.Internal

theorem lhs_bucket_updateBucket [Hashable α] (self : Array (AssocList α β)) (h : 0 < self.size) (k : α)
    (f : AssocList α β → AssocList α β) :
    bucket (updateBucket self h k f) (by simpa using h) k = f (bucket self h k) := by
  unfold bucket updateBucket mkIdx
  simp

end Std.DHashMap.Internal
