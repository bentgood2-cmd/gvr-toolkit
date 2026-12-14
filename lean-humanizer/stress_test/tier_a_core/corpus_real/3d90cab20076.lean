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

theorem lhs_contains_empty {a : α} : (empty : Impl α β).contains a = false := by
  rfl

end Std.DTreeMap.Internal.Impl
