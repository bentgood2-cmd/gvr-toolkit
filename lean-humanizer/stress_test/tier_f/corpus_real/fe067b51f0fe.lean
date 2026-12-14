import Mathlib.RingTheory.HahnSeries.Cardinal

open Cardinal
namespace HahnSeries
variable {Γ R S α : Type*}
section PartialOrder
variable [PartialOrder Γ]
section Zero
variable [Zero R]
end Zero

theorem lhs_cardSupp_single_mul_le [AddCommMonoid Γ] [IsOrderedCancelAddMonoid Γ]
    [NonUnitalNonAssocSemiring R] (x : R⟦Γ⟧) (a : Γ) (r : R) :
    (single a r * x).cardSupp ≤ x.cardSupp := by
  simpa using (cardSupp_mul_le ..).trans (mul_le_mul_left (cardSupp_single_le ..) _)

end PartialOrder
end HahnSeries
