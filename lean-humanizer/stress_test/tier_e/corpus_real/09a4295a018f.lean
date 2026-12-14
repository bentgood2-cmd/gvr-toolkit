import Mathlib.Algebra.MonoidAlgebra.Basic

open Finset
open Finsupp hiding single mapDomain
variable {R S T A B C M N O : Type*}
namespace MonoidAlgebra
section NonUnitalNonAssocAlgebra
variable (R) [Semiring R] [Mul M] [NonUnitalNonAssocSemiring A]
end NonUnitalNonAssocAlgebra
section Algebra
variable [CommSemiring R] [Semiring A] [Algebra R A] [Monoid M] [Monoid N]
end Algebra
section lift
variable [CommSemiring R] [Semiring A] [Semiring B] [Algebra R A] [Algebra R B]
  [Monoid M] [Monoid N] [Monoid O]
end lift
section mapRange
variable [CommSemiring R] [CommSemiring S] [Semiring A] [Semiring B] [Semiring C]
  [Algebra R A] [Algebra R B] [Algebra R C] [Monoid M] [Monoid N]

theorem lhs_mapAlgHom_single (f : A →ₐ[R] B) (m : M) (a : A) :
    mapAlgHom M f (single m a) = single m (f a) := by
  classical ext; simp [single_apply, apply_ite f]

end mapRange
end MonoidAlgebra
