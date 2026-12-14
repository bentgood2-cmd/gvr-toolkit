import Mathlib.Logic.Function.Iterate

universe u v
variable {α : Type u} {β : Type v}
namespace Function
open Function (Commute)
variable (f : α → α)
variable {f}
namespace Semiconj
end Semiconj
namespace Commute
variable {g : α → α}
variable (f)
end Commute
variable (f)

theorem lhs_iterate_succ_apply_p (n : ℕ) (x : α) : f^[n.succ] x = f (f^[n] x) := by
  rw [iterate_succ']
  rfl

end Function
