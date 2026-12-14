import Mathlib.RingTheory.HahnSeries.Addition

open Finset Function
noncomputable section
variable {Γ Γ' R S U V α : Type*}
namespace HahnSeries
section SMulZeroClass
variable [PartialOrder Γ] {V : Type*} [Zero V] [SMulZeroClass R V]
end SMulZeroClass
section Addition
variable [PartialOrder Γ]
section AddMonoid
variable [AddMonoid R]

theorem lhs_addOppositeEquiv_symm_support (x : R⟦Γ⟧ᵃᵒᵖ) :
    (addOppositeEquiv.symm x).support = x.unop.support := by
  rw [← addOppositeEquiv_support, AddEquiv.apply_symm_apply]

end AddMonoid
end Addition
end HahnSeries
end
