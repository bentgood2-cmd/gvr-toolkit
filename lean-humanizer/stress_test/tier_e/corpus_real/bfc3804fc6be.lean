import Mathlib.Algebra.Lie.Submodule

universe u v w w₁ w₂
section LieSubmodule
variable (R : Type u) (L : Type v) (M : Type w)
variable [CommRing R] [LieRing L] [AddCommGroup M] [Module R M]
variable [LieRingModule L M]
namespace LieSubmodule
variable {R L M}
variable (N N' : LieSubmodule R L M)
variable [LieAlgebra R L]
variable [LieModule R L M]
end LieSubmodule
variable {R M}

theorem Submodule.lhs_exists_lieSubmodule_coe_eq_iff (p : Submodule R M) :
    (∃ N : LieSubmodule R L M, ↑N = p) ↔ ∀ (x : L) (m : M), m ∈ p → ⁅x, m⁆ ∈ p := by
  constructor
  · rintro ⟨N, rfl⟩ _ _; exact N.lie_mem
  · intro h; use { p with lie_mem := @h }

end LieSubmodule
