import Mathlib.Analysis.BoxIntegral.UnitPartition

noncomputable section
variable {ι : Type*}
open scoped Topology
section hasIntegralVertices
open Bornology
end hasIntegralVertices
namespace BoxIntegral.unitPartition
open Bornology MeasureTheory Fintype BoxIntegral
variable (n : ℕ)
variable [NeZero n]

theorem lhs_tag_injective : Function.Injective (fun ν : ι → ℤ ↦ tag n ν) := by
  refine fun _ _ h ↦ funext_iff.mpr fun i ↦ ?_
  have := congr($h i)
  simp_rw [tag_apply, div_left_inj₀ (c := (n : ℝ)) (Nat.cast_ne_zero.mpr (NeZero.ne n)),
    add_left_inj, Int.cast_inj] at this
  exact this

end BoxIntegral.unitPartition
end
