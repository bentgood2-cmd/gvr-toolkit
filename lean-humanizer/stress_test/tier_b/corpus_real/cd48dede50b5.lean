import Mathlib.LinearAlgebra.Matrix.Hermitian

namespace Matrix
variable {α β m n : Type*} {A : Matrix n n α}
section Star
variable [Star α] [Star β]
end Star
section InvolutiveStar
variable [InvolutiveStar α]
end InvolutiveStar
section AddMonoid
variable [AddMonoid α] [StarAddMonoid α]
end AddMonoid
section AddCommMonoid
variable [AddCommMonoid α] [StarAddMonoid α]
end AddCommMonoid
section AddGroup
variable [AddGroup α] [StarAddMonoid α]
end AddGroup
section StarModule
variable {R : Type*} [Star R] [Star α] [SMul R α] [StarModule R α]
end StarModule
section MulAction_StarModule
variable {R : Type*} [Monoid R] [Star R] [Star α] [MulAction R α] [StarModule R α]
end MulAction_StarModule
section NonUnitalSemiring
variable [NonUnitalSemiring α] [StarRing α]
end NonUnitalSemiring
section NonAssocSemiring
variable [NonAssocSemiring α] [StarRing α]
end NonAssocSemiring
section Semiring
variable [Semiring α] [StarRing α]
end Semiring
section Ring
variable [Ring α] [StarRing α]
end Ring
section CommRing
variable [CommRing α] [StarRing α]

theorem IsHermitian.lhs_adjugate [Fintype m] [DecidableEq m] {A : Matrix m m α} (hA : A.IsHermitian) :
    A.adjugate.IsHermitian := by simp [IsHermitian, adjugate_conjTranspose, hA.eq]

end CommRing
end Matrix
