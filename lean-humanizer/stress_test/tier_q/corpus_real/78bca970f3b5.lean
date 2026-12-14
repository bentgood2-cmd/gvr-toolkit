import Mathlib.Topology.Algebra.Module.ContinuousLinearMap.Invertible

set_option doc.verso true
set_option doc.verso.suggestions false
open scoped Ring
namespace ContinuousLinearMap
variable {R : Type*} {M M₂ M₃ : Type*}
  [TopologicalSpace M] [TopologicalSpace M₂] [TopologicalSpace M₃]
variable [Semiring R]
  [AddCommMonoid M] [Module R M]
  [AddCommMonoid M₂] [Module R M₂]
  [AddCommMonoid M₃] [Module R M₃]
namespace IsInvertible
variable {f : M →L[R] M₂}

theorem lhs_inverse_inverse (hf : f.IsInvertible) : f.inverse.inverse = f := by
  rcases hf with ⟨e, rfl⟩
  simp

end IsInvertible
end ContinuousLinearMap
