import Mathlib.Algebra.Star.NonUnitalSubalgebra

open Module
namespace StarMemClass
end StarMemClass
universe u u' v w w' w''
variable {R' : Type u'} {R : Type u}
variable {A : Type v} {B : Type w} {C : Type w'}
namespace NonUnitalStarSubalgebraClass
variable [CommSemiring R] [NonUnitalNonAssocSemiring A]
variable [Star A] [Module R A]
variable {S : Type w''} [SetLike S A] [NonUnitalSubsemiringClass S A]
variable [hSR : SMulMemClass S R A] [StarMemClass S A] (s : S)
end NonUnitalStarSubalgebraClass
namespace NonUnitalStarSubalgebra
variable [CommSemiring R]
  [NonUnitalNonAssocSemiring A] [Module R A] [Star A]
  [NonUnitalNonAssocSemiring B] [Module R B] [Star B]
  [NonUnitalNonAssocSemiring C] [Module R C] [Star C]
variable (S : NonUnitalStarSubalgebra R A)
section
end
section
end
end NonUnitalStarSubalgebra
namespace NonUnitalSubalgebra
variable [CommSemiring R] [NonUnitalSemiring A] [Module R A] [Star A]
variable (s : NonUnitalSubalgebra R A)
end NonUnitalSubalgebra
namespace NonUnitalStarAlgHom
variable [CommSemiring R]
  [NonUnitalNonAssocSemiring A] [Module R A] [Star A]
  [NonUnitalNonAssocSemiring B] [Module R B] [Star B]
  [NonUnitalNonAssocSemiring C] [Module R C] [Star C]
end NonUnitalStarAlgHom
namespace StarAlgEquiv
variable [CommSemiring R]
  [NonUnitalSemiring A] [Module R A] [Star A]
  [NonUnitalSemiring B] [Module R B] [Star B]
  [NonUnitalSemiring C] [Module R C] [Star C]
end StarAlgEquiv
namespace NonUnitalSubalgebra
open scoped Pointwise
variable [CommSemiring R] [StarRing R]
  [NonUnitalSemiring A] [StarRing A] [Module R A]
  [StarModule R A]
variable [IsScalarTower R A A] [SMulCommClass R A A]
end NonUnitalSubalgebra
namespace NonUnitalStarAlgebra
variable [CommSemiring R] [StarRing R]
  [NonUnitalSemiring A] [StarRing A] [Module R A]
  [NonUnitalSemiring B] [StarRing B] [Module R B]
section StarSubAlgebraA
variable [IsScalarTower R A A] [SMulCommClass R A A] [StarModule R A]
open scoped Pointwise
open NonUnitalStarSubalgebra
variable (R)
variable {R}
end StarSubAlgebraA
end NonUnitalStarAlgebra
namespace NonUnitalStarSubalgebra
open NonUnitalStarAlgebra
variable [CommSemiring R]
  [NonUnitalSemiring A] [StarRing A] [Module R A]
  [NonUnitalSemiring B] [StarRing B] [Module R B]
variable (S : NonUnitalStarSubalgebra R A)
section StarSubalgebra
variable [StarRing R]
variable [IsScalarTower R A A] [SMulCommClass R A A] [StarModule R A]
variable [IsScalarTower R B B] [SMulCommClass R B B] [StarModule R B]
end StarSubalgebra
section Prod
variable (S₁ : NonUnitalStarSubalgebra R B)
variable [StarRing R]
variable [IsScalarTower R A A] [SMulCommClass R A A] [StarModule R A]
variable [IsScalarTower R B B] [SMulCommClass R B B] [StarModule R B]
end Prod
section iSupLift
variable {ι : Type*}
variable [StarRing R] [IsScalarTower R A A] [SMulCommClass R A A] [StarModule R A]
section StarSubalgebraB
variable [IsScalarTower R B B] [SMulCommClass R B B] [StarModule R B]
end StarSubalgebraB
variable [Nonempty ι] {K : ι → NonUnitalStarSubalgebra R A} {dir : Directed (· ≤ ·) K}
  {f : ∀ i, K i →⋆ₙₐ[R] B} {hf : ∀ (i j : ι) (h : K i ≤ K j), f i = (f j).comp (inclusion h)}
  {T : NonUnitalStarSubalgebra R A} {hT : T = iSup K}

theorem lhs_iSupLift_of_mem {i : ι} (x : T) (hx : (x : A) ∈ K i) :
    iSupLift K dir f hf T hT x = f i ⟨x, hx⟩ := by
  subst hT
  dsimp [iSupLift]
  apply Set.iUnionLift_of_mem

end iSupLift
end NonUnitalStarSubalgebra
