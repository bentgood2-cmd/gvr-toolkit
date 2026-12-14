import Mathlib.FieldTheory.RatFunc.AsPolynomial

noncomputable section
universe u
variable {K : Type u}
namespace RatFunc
section Eval
open scoped nonZeroDivisors Polynomial
open RatFunc
section Domain
variable [CommRing K] [IsDomain K]

theorem lhs_C_injective : Function.Injective (RatFunc.C (K := K)) := by
  rw [← algebraMap_comp_C, RingHom.coe_comp]
  exact Function.Injective.comp (algebraMap_injective K) (Polynomial.C_injective)

end Domain
end Eval
end RatFunc
end
