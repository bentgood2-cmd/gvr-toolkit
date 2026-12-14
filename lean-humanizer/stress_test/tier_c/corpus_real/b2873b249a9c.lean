import Mathlib.Topology.Order.ExtendFrom

set_option doc.verso true
set_option doc.verso.suggestions false
open Filter Set
open scoped Topology
variable {α β : Type*} [TopologicalSpace α] [LinearOrder α] [DenselyOrdered α] [OrderTopology α]
  [TopologicalSpace β] {f : α → β} {a b : α} {la lb : β}
section RegularSpace
variable [RegularSpace β]
end RegularSpace
section T2Space
variable [T2Space β]

theorem lhs_eq_lim_at_left_extendFrom_Ioo (hab : a < b)
    (ha : Tendsto f (𝓝[>] a) (𝓝 la)) : extendFrom (Ioo a b) f a = la := by
  apply extendFrom_eq
  · rw [closure_Ioo hab.ne]
    simp only [le_of_lt hab, left_mem_Icc]
  · simpa [hab]

end T2Space
