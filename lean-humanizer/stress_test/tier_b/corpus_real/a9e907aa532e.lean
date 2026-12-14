import Mathlib.Analysis.BoxIntegral.Partition.Basic

open Set Finset Function
open scoped NNReal
noncomputable section
namespace BoxIntegral
variable {ι : Type*}
namespace Prepartition
variable {I J J₁ J₂ : Box ι} (π : Prepartition I) {π₁ π₂ : Prepartition I} {x : ι → ℝ}
variable {πi πi₁ πi₂ : ∀ J : Box ι, Prepartition J}
section Distortion
variable [Fintype ι]

theorem lhs_distortion_biUnion (π : Prepartition I) (πi : ∀ J, Prepartition J) :
    (π.biUnion πi).distortion = π.boxes.sup fun J => (πi J).distortion := by
  classical exact sup_biUnion _ _

end Distortion
end Prepartition
end BoxIntegral
end
