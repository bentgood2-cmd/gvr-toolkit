import Mathlib.Topology.UrysohnsLemma

variable {X : Type*} [TopologicalSpace X]
open Set Filter TopologicalSpace Filter
open scoped Topology Pointwise
namespace Urysohns
namespace CU
variable {P : Set X → Set X → Prop}

theorem lhs_lim_of_mem_C (c : CU P) (x : X) (h : x ∈ c.C) : c.lim x = 0 := by
  simp only [CU.lim, approx_of_mem_C, h, ciSup_const]

end CU
end Urysohns
