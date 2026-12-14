import Mathlib.LinearAlgebra.QuadraticForm.Basis

set_option doc.verso true
set_option doc.verso.suggestions false
open LinearMap (BilinMap)
open Module
namespace QuadraticMap
variable {ι R M N : Type*}
section Finsupp
variable [CommRing R] [AddCommGroup M] [AddCommGroup N] [Module R M] [Module R N]
open Finsupp

theorem lhs_sum_polar_sub_repr_sq (Q : QuadraticMap R M N) (bm : Basis ι R M) (x : M) :
    linearCombination R (polarSym2 Q ∘ Sym2.map bm) (bm.repr x).sym2Mul -
      linearCombination R (Q ∘ bm) (bm.repr x * bm.repr x) = Q x := by
  rw [← apply_linearCombination', Basis.linearCombination_repr]

end Finsupp
end QuadraticMap
