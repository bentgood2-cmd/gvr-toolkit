import Mathlib.Data.Matrix.Basic

universe u u' v w
variable {l m n : Type*}
variable {R S T A α β γ : Type*}
namespace Matrix
section
variable (R)
end
end Matrix
open Matrix
namespace Matrix
section Diagonal
variable [DecidableEq n]
variable (n α)
variable (R)
variable {n α R}
section One
variable [Zero α] [One α]
end One
end Diagonal
section Diag
variable (n α)
variable (R)
variable {n α R}
end Diag
open Matrix
section NonAssocSemiring
variable [NonAssocSemiring α]
variable (α n)
end NonAssocSemiring
section Semiring
variable [Semiring α]
section Scalar
variable [DecidableEq n] [Fintype n] [DecidableEq m] [Fintype m]
end Scalar
end Semiring
section Algebra
variable [Fintype n] [DecidableEq n]
variable [CommSemiring R] [Semiring α] [Semiring β] [Algebra R α] [Algebra R β]
variable (R)
variable (n)
end Algebra
section AddHom
variable [Add α]
end AddHom
section AddMonoidHom
variable [AddZeroClass α]
end AddMonoidHom
section LinearMap
variable [Semiring R] [AddCommMonoid α] [Module R α]
end LinearMap
end Matrix
namespace Equiv
end Equiv
namespace AddMonoidHom
section AddZeroClass
variable [AddZeroClass α] [AddZeroClass β] [AddZeroClass γ]
end AddZeroClass
end AddMonoidHom
namespace AddEquiv
variable [Add α] [Add β] [Add γ]
end AddEquiv
namespace LinearMap
variable [Semiring R] [Semiring S] [Semiring T]
variable {σᵣₛ : R →+* S} {σₛₜ : S →+* T} {σᵣₜ : R →+* T} [RingHomCompTriple σᵣₛ σₛₜ σᵣₜ]
section AddCommMonoid
variable [AddCommMonoid α] [AddCommMonoid β] [AddCommMonoid γ]
variable [Module R α] [Module S β] [Module T γ]
end AddCommMonoid
section
variable [AddCommMonoid α] [AddCommGroup β]
variable [Module R α] [Module S β]
end
end LinearMap
namespace LinearEquiv
variable [Semiring R] [Semiring S] [Semiring T]
variable [AddCommMonoid α] [AddCommMonoid β] [AddCommMonoid γ]
variable [Module R α] [Module S β] [Module T γ]
variable {σᵣₛ : R →+* S} {σₛₜ : S →+* T} {σᵣₜ : R →+* T} [RingHomCompTriple σᵣₛ σₛₜ σᵣₜ]
variable {σₛᵣ : S →+* R} {σₜₛ : T →+* S} {σₜᵣ : T →+* R} [RingHomCompTriple σₜₛ σₛᵣ σₜᵣ]
variable [RingHomInvPair σᵣₛ σₛᵣ] [RingHomInvPair σₛᵣ σᵣₛ]
variable [RingHomInvPair σₛₜ σₜₛ] [RingHomInvPair σₜₛ σₛₜ]
variable [RingHomInvPair σᵣₜ σₜᵣ] [RingHomInvPair σₜᵣ σᵣₜ]

theorem lhs_entryLinearMap_comp_mapMatrix (f : α ≃ₛₗ[σᵣₛ] β) (i : m) (j : n) :
    (entryLinearMap S _ i j).comp f.mapMatrix.toLinearMap =
      f.toLinearMap.comp (entryLinearMap R _ i j) := by
  simp only [mapMatrix_toLinearMap, LinearMap.entryLinearMap_comp_mapMatrix]

end LinearEquiv
