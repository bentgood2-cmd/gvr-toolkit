import Mathlib.RingTheory.HahnSeries.Multiplication

open Finset Function HahnSeries Pointwise
noncomputable section
variable {Γ Γ' R S V : Type*}
namespace HahnSeries
variable [Zero Γ] [PartialOrder Γ]
end HahnSeries
namespace HahnModule
section
variable [PartialOrder Γ] [Zero V] [SMul R V]
end
section SMul
variable [PartialOrder Γ] [SMul R V]
variable [PartialOrder Γ'] [VAdd Γ Γ'] [IsOrderedCancelVAdd Γ Γ'] [Zero R] [AddCommMonoid V]
end SMul
section SMulZeroClass
variable [PartialOrder Γ] [PartialOrder Γ'] [VAdd Γ Γ'] [IsOrderedCancelVAdd Γ Γ']
  [AddCommMonoid V]
variable [Zero R]
end SMulZeroClass
section DistribSMul
variable [PartialOrder Γ] [PartialOrder Γ'] [VAdd Γ Γ'] [IsOrderedCancelVAdd Γ Γ'] [AddCommMonoid V]
end DistribSMul
end HahnModule
namespace HahnSeries
section mul
variable [AddCommMonoid Γ] [PartialOrder Γ] [IsOrderedCancelAddMonoid Γ]
end mul
section orderLemmas
variable [AddCommMonoid Γ] [LinearOrder Γ] [IsOrderedCancelAddMonoid Γ]
  [NonUnitalNonAssocSemiring R]
end orderLemmas
section Ring
variable [AddCommMonoid Γ] [PartialOrder Γ] [IsOrderedCancelAddMonoid Γ]
end Ring
end HahnSeries
namespace HahnModule
variable [AddCommMonoid Γ] [PartialOrder Γ] [IsOrderedCancelAddMonoid Γ]
variable [PartialOrder Γ'] [AddAction Γ Γ'] [IsOrderedCancelVAdd Γ Γ'] [AddCommMonoid V]
end HahnModule
namespace HahnSeries
section PartialOrder
variable [AddCommMonoid Γ] [PartialOrder Γ] [IsOrderedCancelAddMonoid Γ]
section NonUnitalNonAssocSemiring
variable [NonUnitalNonAssocSemiring R]
end NonUnitalNonAssocSemiring
section Semiring
variable [Semiring R]
end Semiring
section NonAssocSemiring
variable [NonAssocSemiring R]

theorem lhs_map_C [NonAssocSemiring S] (a : R) (f : R →+* S) :
    ((C a).map f : S⟦Γ⟧) = C (f a) := by
  ext g
  by_cases h : g = 0 <;> simp [h]

end NonAssocSemiring
end PartialOrder
end HahnSeries
end
