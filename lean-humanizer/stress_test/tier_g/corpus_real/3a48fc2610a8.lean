import Mathlib.NumberTheory.RamificationInertia.Basic

namespace Ideal
universe u v
variable {R : Type u} [CommRing R]
variable {S : Type v} [CommRing S] [Algebra R S]
variable (p : Ideal R) (P : Ideal S)
local notation "f" => algebraMap R S
open Module
open UniqueFactorizationMonoid
attribute [local instance] Ideal.Quotient.field
section FinrankQuotientMap
open scoped nonZeroDivisors
variable {K : Type*} [Field K] [Algebra R K]
variable {L : Type*} [Field L] [Algebra S L] [IsFractionRing S L]
variable {V V' V'' : Type*}
variable [AddCommGroup V] [Module R V] [Module K V] [IsScalarTower R K V]
variable [AddCommGroup V'] [Module R V'] [Module S V'] [IsScalarTower R S V']
variable [AddCommGroup V''] [Module R V'']
variable (K)
open scoped Matrix
variable [hRK : IsFractionRing R K]
variable (L)
end FinrankQuotientMap
section FactLeComap
local notation "e" => ramificationIdx' p P
attribute [local instance] Ideal.Quotient.algebraQuotientOfRamificationIdxNeZero

theorem lhs_quotientToQuotientRangePowQuotSuccAux_mk {i : ℕ} {a : S} (a_mem : a ∈ P ^ i) (x : S) :
    quotientToQuotientRangePowQuotSuccAux p P a_mem (Submodule.Quotient.mk x) =
      Submodule.Quotient.mk ⟨_, Ideal.mem_map_of_mem _ (Ideal.mul_mem_right x _ a_mem)⟩ := by
  apply Quotient.map'_mk''

end FactLeComap
end Ideal
