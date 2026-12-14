import Mathlib.RingTheory.Ideal.Quotient.PowTransition

open Ideal Quotient
variable {R : Type*} [Ring R] {I J K : Ideal R}
    {M : Type*} [AddCommGroup M] [Module R M]
namespace Submodule
open Submodule
section
end
variable (I M)
end Submodule
namespace Ideal
namespace Quotient
variable [I.IsTwoSided]
variable (I)
end Quotient
end Ideal
variable {R : Type*} [CommRing R] (I : Ideal R)
section powSMulQuotInclusion
variable {M : Type*} [AddCommGroup M] [Module R M] {a b c : ℕ}
namespace Submodule

theorem lhs_powSMulQuotInclusion_injective {a b c : ℕ} (h : c = b + a) (N : Submodule R M) :
    Function.Injective (powSMulQuotInclusion I M h N) := by
  rw [← LinearMap.ker_eq_bot]
  simp [powSMulQuotInclusion, mapQ, ← le_bot_iff, ker_liftQ, LinearMap.ker_comp, pow_add, mul_smul,
    map_le_iff_le_comap, ← Submodule.map_le_map_iff_of_injective (I ^ a • N).subtype_injective, h]

end Submodule
end powSMulQuotInclusion
