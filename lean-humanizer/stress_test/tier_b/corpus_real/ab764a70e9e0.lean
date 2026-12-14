import Mathlib.RingTheory.PowerSeries.WeierstrassPreparation

open scoped Polynomial
namespace PowerSeries
variable {A : Type*} [CommRing A]
section IsWeierstrassDivisionAt
variable (f g q : A⟦X⟧) (r : A[X]) (I : Ideal A)
variable {f g q r I}
namespace IsWeierstrassDivisionAt
end IsWeierstrassDivisionAt
end IsWeierstrassDivisionAt
section IsWeierstrassDivisorAt
variable (g : A⟦X⟧) (I : Ideal A)
namespace IsWeierstrassDivisorAt
variable {g I} (H : g.IsWeierstrassDivisorAt I)
variable (a : A) (f f' : A⟦X⟧)

theorem lhs_div_add [IsAdicComplete I A] : H.div (f + f') = H.div f + H.div f' := by
  have H1 := (H.isWeierstrassDivisionAt_div_mod f).add (H.isWeierstrassDivisionAt_div_mod f')
  have H2 := H.isWeierstrassDivisionAt_div_mod (f + f')
  exact (H.eq_of_mul_add_eq_mul_add H2.degree_lt H1.degree_lt
    (H2.eq_mul_add.symm.trans H1.eq_mul_add)).1

end IsWeierstrassDivisorAt
end IsWeierstrassDivisorAt
end PowerSeries
