import Std.Data.DTreeMap.Internal.Lemmas

set_option linter.missingDocs true
set_option autoImplicit false
open Std.Internal.List
open Std.Internal
universe u v w w'
namespace Std.DTreeMap.Internal.Impl
variable {α : Type u} {β : α → Type v} {γ : α → Type w} {instOrd : Ord α} {t : Impl α β}
attribute [local instance low] beqOfOrd
open Lean

theorem lhs_size_insert [TransOrd α] (h : t.WF) {k : α} {v : β k} :
    (t.insert k v h.balanced).impl.size = if t.contains k then t.size else t.size + 1 := by
  simp_to_model [insert, size, contains] using List.length_insertEntry

end Std.DTreeMap.Internal.Impl
