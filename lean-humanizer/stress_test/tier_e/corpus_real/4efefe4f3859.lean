import Mathlib.Dynamics.TopologicalEntropy.Subset

namespace Dynamics
open ExpGrowth Set UniformSpace
open scoped SetRel Uniformity
variable {X : Type*} {T : X → X} {F G s t : Set X} {U V : SetRel X X} {n : ℕ}
section Subset

theorem lhs_coverEntropyEntourage_monotone (T : X → X) (U : SetRel X X) :
    Monotone fun F : Set X ↦ coverEntropyEntourage T F U := by
  refine fun F G F_G ↦ ExpGrowth.expGrowthSup_monotone fun n ↦ ?_
  exact ENat.toENNReal_mono (coverMincard_monotone_subset T U n F_G)

end Subset
end Dynamics
