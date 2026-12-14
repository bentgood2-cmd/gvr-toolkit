import Mathlib.RingTheory.AdjoinRoot

noncomputable section
open Algebra (FinitePresentation FiniteType)
open Ideal Module Polynomial
variable {R S T U K : Type*}
namespace AdjoinRoot
section CommRing
variable [CommRing R] (f g : R[X])
section Algebra
variable [CommSemiring S] [Semiring T] [Algebra S R] [Algebra S T] (p : R[X])
variable {p}

theorem lhs_algHom_ext_p {f g : AdjoinRoot p →ₐ[S] T}
    (hAlg : f.comp (ofAlgHom S p) = g.comp (ofAlgHom S p))
    (hRoot : f (root p) = g (root p)) : f = g := by
  apply AlgHom.toRingHom_injective; exact ringHom_ext congr(($hAlg).toRingHom) hRoot

end Algebra
end CommRing
end AdjoinRoot
end
