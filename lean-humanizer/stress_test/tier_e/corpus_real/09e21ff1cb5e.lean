import Mathlib.Algebra.Module.LinearMap.FiniteRange

open LinearMap Submodule Module
namespace LinearMap
variable {K V V₂ V₃ : Type*}
section Semiring
variable [Semiring K]
  [AddCommMonoid V] [Module K V]
  [AddCommMonoid V₂] [Module K V₂]
  [AddCommMonoid V₃] [Module K V₃]
end Semiring
section Ring
variable [Ring K]
  [AddCommGroup V] [Module K V]
  [AddCommGroup V₂] [Module K V₂]
  [AddCommGroup V₃] [Module K V₃]

theorem HasNoetherianRange.lhs_comp_right {v : V₂ →ₗ[K] V₃} (h : v.HasNoetherianRange)
    (u : V →ₗ[K] V₂) : (v ∘ₗ u).HasNoetherianRange := by
  rw [HasNoetherianRange, LinearMap.range_comp] at *
  exact isNoetherian_of_le map_le_range

end Ring
end LinearMap
