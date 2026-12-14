import Mathlib.RingTheory.HahnSeries.Summable

open Finset Function
open scoped Pointwise
noncomputable section
variable {Γ Γ' R V α β : Type*}
namespace HahnSeries
section
end
namespace SummableFamily
section AddCommMonoid
variable [PartialOrder Γ] [AddCommMonoid R]
section SMul
variable {M} [SMulZeroClass M R]
end SMul
end AddCommMonoid
section AddCommGroup
variable [PartialOrder Γ] [AddCommGroup R] {s t : SummableFamily Γ R α} {a : α}
end AddCommGroup
section SMul
variable [PartialOrder Γ] [PartialOrder Γ'] [AddCommMonoid V]
variable [AddCommMonoid R] [SMulWithZero R V]
variable [VAdd Γ Γ'] [IsOrderedCancelVAdd Γ Γ']
open HahnModule
end SMul
section Semiring
variable [AddCommMonoid Γ] [PartialOrder Γ] [IsOrderedCancelAddMonoid Γ]
  [PartialOrder Γ'] [AddAction Γ Γ'] [IsOrderedCancelVAdd Γ Γ'] [Semiring R]
end Semiring
section OfFinsupp
variable [PartialOrder Γ] [AddCommMonoid R]

theorem lhs_hsum_ofFinsupp {f : α →₀ R⟦Γ⟧} : (ofFinsupp f).hsum = f.sum fun _ => id := by
  ext g
  simp only [coeff_hsum, coe_ofFinsupp, Finsupp.sum]
  simp_rw [← coeff.addMonoidHom_apply, id]
  rw [map_sum, finsum_eq_sum_of_support_subset]
  intro x h
  simp only [mem_coe, Finsupp.mem_support_iff, Ne]
  contrapose h
  simp [h]

end OfFinsupp
end SummableFamily
end HahnSeries
end
