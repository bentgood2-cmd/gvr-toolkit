import Mathlib.Order.RelSeries

open scoped SetRel
variable {α : Type*} (r : SetRel α α)
variable {β : Type*} (s : SetRel β β)
namespace RelSeries
variable {r}

theorem lhs_toList_singleton (x : α) : (singleton r x).toList = [x] := by simp [toList, singleton]

end RelSeries
