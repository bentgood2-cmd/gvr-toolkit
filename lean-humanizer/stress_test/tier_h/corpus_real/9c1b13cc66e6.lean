import Mathlib.Data.Seq.Defs

namespace Stream'
universe u v w
namespace Seq
variable {α : Type u} {β : Type v} {γ : Type w}
section Bisim
variable (R : Seq α → Seq α → Prop)
local infixl:50 " ~ " => R
end Bisim

theorem lhs_cons_not_terminatedAt_zero {x : α} {s : Seq α} :
    ¬(cons x s).TerminatedAt 0 := by
  simp [TerminatedAt]

end Seq
end Stream'
