import Mathlib.RingTheory.FiniteType

open Function (Surjective)
open Polynomial
section ModuleAndAlgebra
universe uR uS uA uB uM uN
variable (R : Type uR) (S : Type uS) (A : Type uA) (B : Type uB)
namespace Module
variable [Semiring R]
namespace Finite
variable {R S M N}
section Algebra
end Algebra
end Finite
end Module
namespace Algebra
variable [CommSemiring R] [CommSemiring S] [Semiring A] [Semiring B]
variable [Algebra R S] [Algebra R A] [Algebra R B]
namespace FiniteType
variable {R S A B}
end FiniteType
end Algebra
end ModuleAndAlgebra
namespace RingHom
variable {A B C : Type*} [CommRing A] [CommRing B] [CommRing C]
namespace Finite
end Finite
namespace FiniteType
end FiniteType
end RingHom
namespace AlgHom
variable {R A B C : Type*} [CommRing R]
variable [CommRing A] [CommRing B] [CommRing C]
variable [Algebra R A] [Algebra R B] [Algebra R C]
namespace Finite
end Finite
namespace FiniteType
variable (R A)
variable {R A}
end FiniteType
end AlgHom
section MonoidAlgebra
variable {R : Type*} {M : Type*}
namespace AddMonoidAlgebra
open Algebra AddSubmonoid Submodule
section Span
section Semiring
variable [CommSemiring R] [AddMonoid M]
end Semiring
section Ring
variable [CommRing R] [AddMonoid M]
end Ring
end Span
variable [AddMonoid M]
variable (R M)
variable {R M}
end AddMonoidAlgebra
namespace MonoidAlgebra
open Algebra Submonoid Submodule
section Span
section Semiring
variable [CommSemiring R] [Monoid M]

theorem lhs_support_gen_of_gen_p {S : Set R[M]} (hS : Algebra.adjoin R S = ⊤) :
    Algebra.adjoin R (of R M '' ⋃ f ∈ S, (f.coeff.support : Set M)) = ⊤ := by
  suffices of R M '' ⋃ f ∈ S, f.coeff.support = ⋃ f ∈ S, of R M '' f.coeff.support by
    rw [this]
    exact support_gen_of_gen hS
  simp only [Set.image_iUnion]

end Semiring
end Span
end MonoidAlgebra
end MonoidAlgebra
