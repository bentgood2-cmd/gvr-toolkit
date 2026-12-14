import Std.Data.DTreeMap.Internal.Balancing

set_option autoImplicit false
set_option linter.all true
universe u v w w'
variable {α : Type u} {β : α → Type v} {γ : α → Type w} {δ : Type w} {m : Type w → Type w'}
namespace Std.DTreeMap.Internal.Impl
section
open Lean.Parser.Tactic
end

theorem lhs_size_rotateR {k : α} {v : β k} {lk : α} {lv : β lk} {ll lr : Impl α β} {r : Impl α β}
    (h : lr.Balanced) :
    (rotateR k v lk lv ll lr r).size = (bin k v (bin lk lv ll lr) r).size := by
  simp only [rotateR]
  repeat' split
  · apply size_singleR
  · apply size_singleR
  · simp only [size_doubleR, size_bin, size_inner, h.eq]

end Std.DTreeMap.Internal.Impl
