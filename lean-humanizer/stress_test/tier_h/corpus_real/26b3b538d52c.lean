import Mathlib.LinearAlgebra.FiniteDimensional.Basic

universe u v v' w
open Cardinal Function Module Submodule
variable {K : Type u} {V : Type v}
namespace FiniteDimensional
section DivisionRing
variable [DivisionRing K] [AddCommGroup V] [Module K V]
section
open Finset
variable {L : Type*} [Field L] [LinearOrder L] [IsStrictOrderedRing L]
variable {W : Type v} [AddCommGroup W] [Module L W]
end
end DivisionRing
end FiniteDimensional
section ZeroRank
variable [DivisionRing K] [AddCommGroup V] [Module K V]
variable (K V)
end ZeroRank
namespace Submodule
open Module
section DivisionRing
variable [DivisionRing K] [AddCommGroup V] [Module K V]
end DivisionRing
end Submodule
section
variable [DivisionRing K] [AddCommGroup V] [Module K V]
end
namespace Submodule
variable [DivisionRing K] [AddCommGroup V] [Module K V]
end Submodule
namespace Subalgebra
variable {K L : Type*} [Field K] [Ring L] [Algebra K L] {F E : Subalgebra K L}
  [hfin : FiniteDimensional K E]
end Subalgebra
namespace LinearMap
open Module
section DivisionRing
variable [DivisionRing K] [AddCommGroup V] [Module K V] {V₂ : Type v'} [AddCommGroup V₂]
  [Module K V₂]

theorem lhs_surjective_of_injective [FiniteDimensional K V] {f : V →ₗ[K] V} (hinj : Injective f) :
    Surjective f := by
  have h := rank_range_of_injective _ hinj
  rw [← finrank_eq_rank, ← finrank_eq_rank, Nat.cast_inj] at h
  exact range_eq_top.1 (eq_top_of_finrank_eq h)

end DivisionRing
end LinearMap
