import Mathlib.Topology.Homotopy.HSpaces

universe u v
noncomputable section
open scoped unitInterval
open Path ContinuousMap Set.Icc TopologicalSpace
open scoped HSpaces
namespace IsTopologicalGroup
end IsTopologicalGroup
namespace unitInterval
end unitInterval
namespace Path
open unitInterval
variable {X : Type u} [TopologicalSpace X] {x y : X}

theorem lhs_delayReflLeft_zero (γ : Path x y) : delayReflLeft 0 γ = (Path.refl x).trans γ := by
  simp only [delayReflLeft, delayReflRight_zero, trans_symm, refl_symm, Path.symm_symm]

end Path
end
