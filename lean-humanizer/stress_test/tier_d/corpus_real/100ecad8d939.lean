import Mathlib.Topology.InductiveDimension.Functions

set_option doc.verso true
set_option doc.verso.suggestions false
open Set Topology TopologicalSpace
variable {X Y : Type*} [TopologicalSpace X] [TopologicalSpace Y]

theorem Topology.IsInducing.lhs_hasSmallInductiveDimensionLT {f : X → Y} (hf : IsInducing f)
    {n : ℕ} (h : HasSmallInductiveDimensionLT Y n) : HasSmallInductiveDimensionLT X n := by
  induction h generalizing X with
  | zero => exact hasSmallInductiveDimensionLT_zero_iff.2 (Function.isEmpty f)
  | succ n s hs h ih =>
    refine .succ n _ (hf.isTopologicalBasis hs) (forall_mem_image.mpr fun U hU ↦ ?_)
    have : MapsTo f (frontier (f ⁻¹' U)) (frontier U) := hf.continuous.frontier_preimage_subset U
    exact ih U hU (hf.restrict this)

