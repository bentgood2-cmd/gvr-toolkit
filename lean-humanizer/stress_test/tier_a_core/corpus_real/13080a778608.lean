import Std.Data.DTreeMap.Internal.Model

set_option autoImplicit false
set_option linter.all true
universe u v w
variable {α : Type u} {β : α → Type v} {γ : α → Type w} {δ : Type w}
namespace Std.DTreeMap.Internal
open Std.Internal (IsStrictCut)
namespace Impl
open ExplorationStep
namespace Const
variable {β : Type v}
end Const
namespace Const
variable {β : Type v}
end Const
namespace Const
variable {β : Type v}
end Const
namespace Const
variable {β : Type v}

theorem lhs_entryAtIdx_q_eq_map {t : Impl α fun _ => β} {i : Nat} :
    entryAtIdx? t i = (t.entryAtIdx? i).map (fun x => (x.1, x.2)) := by
  induction t, i using entryAtIdx?.induct_unfolding <;> simp only [Impl.entryAtIdx?, *] <;> rfl

end Const
end Impl
end Std.DTreeMap.Internal
