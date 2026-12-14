import Mathlib.RingTheory.IntegralClosure.IsIntegralClosure.Basic

open Module Polynomial Submodule
section inv
open Algebra
variable {R S : Type*}
variable [Field R] [DivisionRing S] [Algebra R S] {x : S} {A : Subalgebra R S}
end inv
section
variable {R A B S : Type*}
variable [CommRing R] [CommRing A] [Ring B] [CommRing S]
variable [Algebra R A] [Algebra R B] {f : R →+* S}
variable (f : R →+* S) (R A)
variable {R A}
section zpow
variable {F D : Type*} [Field F] [DivisionRing D] [Algebra F D] {x : D} {A : Subalgebra F D}
end zpow
section Pushout
variable (R S A) [Algebra R S] [int : Algebra.IsIntegral R S]
variable (SA : Type*) [CommRing SA] [Algebra R SA] [Algebra S SA] [Algebra A SA]
  [IsScalarTower R S SA] [IsScalarTower R A SA]
end Pushout
section
variable (p : R[X]) (x : S)
end
end
section IsIntegralClosure
namespace IsIntegralClosure
variable {R A B : Type*} [CommRing R] [CommRing A] [CommRing B]
variable [Algebra R B] [Algebra A B] [IsIntegralClosure A R B]
variable (R B)
variable {R} (A) {B}

theorem lhs_mem_range_algebraMap {C : Type*} [Ring C] [Algebra R C] [Algebra A C] [Algebra B C]
    [FaithfulSMul B C] [IsScalarTower R B C] [IsScalarTower A B C] {x : C} (h : IsIntegral R x) :
    x ∈ Set.range (algebraMap B C) ↔ x ∈ Set.range (algebraMap A C) := by
  constructor
  · rintro ⟨x, rfl⟩
    rw [isIntegral_algebraMap_iff, @IsIntegralClosure.isIntegral_iff A R B] at h
    obtain ⟨x, rfl⟩ := h
    rw [← IsScalarTower.algebraMap_apply]
    exact Set.mem_range_self _
  · rintro ⟨x, rfl⟩
    rw [IsScalarTower.algebraMap_apply A B C]
    exact Set.mem_range_self _

end IsIntegralClosure
end IsIntegralClosure
