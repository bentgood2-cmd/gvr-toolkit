import Mathlib.RepresentationTheory.Basic

open MonoidAlgebra
open LinearMap Module
section
variable (k G V : Type*) [Semiring k] [Monoid G] [AddCommMonoid V] [Module k V]
end
namespace Representation
section trivial
variable (k G V : Type*) [Semiring k] [Monoid G] [AddCommMonoid V] [Module k V]
variable {G V}
variable {k}
end trivial
section Group
variable {k G V : Type*} [Semiring k] [Group G] [AddCommMonoid V] [Module k V]
  (ρ : Representation k G V)
end Group
section MonoidAlgebra
variable {k G V : Type*} [CommSemiring k] [Monoid G] [AddCommMonoid V] [Module k V]
variable (ρ : Representation k G V)
section
variable {k G V : Type*} [Semiring k] [Monoid G] [AddCommMonoid V] [Module k V]
end
section
variable (M : Type*) [AddCommMonoid M] [Module k[G] M]
end
end MonoidAlgebra
section Norm
variable {k G V : Type*} [Semiring k] [Group G] [Fintype G] [AddCommMonoid V] [Module k V]
variable (ρ : Representation k G V)
end Norm
section Subrepresentation
variable {k G V : Type*} [Semiring k] [Monoid G] [AddCommMonoid V] [Module k V]
  (ρ : Representation k G V)
end Subrepresentation
section Quotient
variable {k G V : Type*} [Ring k] [Monoid G] [AddCommGroup V] [Module k V]
  (ρ : Representation k G V)
end Quotient
section OfQuotient
variable {k G V : Type*} [Semiring k] [Group G] [AddCommMonoid V] [Module k V]
variable (ρ : Representation k G V) (S : Subgroup G)
variable [S.Normal]
end OfQuotient
section AddCommGroup
variable {k G V : Type*} [Ring k] [Monoid G] [AddCommGroup V] [Module k V]
variable (ρ : Representation k G V)
end AddCommGroup
section MulAction
variable (k : Type*) [Semiring k] (G : Type*) [Monoid G] (H : Type*) [MulAction G H]
variable {k G H}
end MulAction
section DistribMulAction
variable (k G A : Type*) [Semiring k] [Monoid G] [AddCommMonoid A] [Module k A]
  [DistribMulAction G A] [SMulCommClass G k A]
variable {k G A}
end DistribMulAction
section MulDistribMulAction
variable (M G : Type*) [Monoid M] [CommGroup G] [MulDistribMulAction M G]
end MulDistribMulAction
section Group
section
variable {k G : Type*} [Semiring k] [Group G]
end
variable {k G V : Type*} [CommSemiring k] [Group G] [AddCommMonoid V] [Module k V]
  (ρ : Representation k G V)
section Finite
variable [Fintype G]
open Finsupp
end Finite
section Cyclic
end Cyclic
end Group
section DirectSum
variable {k G : Type*} [Semiring k] [Monoid G]
variable {ι : Type*} {V : ι → Type*}
variable [(i : ι) → AddCommMonoid (V i)] [(i : ι) → Module k (V i)]
variable (ρ : (i : ι) → Representation k G (V i))
open DirectSum
end DirectSum
section Prod
variable {k G V W : Type*} [Semiring k] [Monoid G]
variable [AddCommMonoid V] [Module k V] [AddCommMonoid W] [Module k W]
variable (ρV : Representation k G V) (ρW : Representation k G W)
end Prod
section TensorProduct
variable {k G V W : Type*} [CommSemiring k] [Monoid G]
variable [AddCommMonoid V] [Module k V] [AddCommMonoid W] [Module k W]
variable (ρV : Representation k G V) (ρW : Representation k G W)
open TensorProduct
local notation ρV " ⊗ " ρW => tprod ρV ρW
end TensorProduct
section LinearHom
variable {k G V W : Type*} [CommSemiring k] [Group G]
variable [AddCommMonoid V] [Module k V] [AddCommMonoid W] [Module k W]
variable (ρV : Representation k G V) (ρW : Representation k G W)

theorem lhs_dualTensorHom_comm (g : G) :
    dualTensorHom k V W ∘ₗ TensorProduct.map (ρV.dual g) (ρW g) =
      (linHom ρV ρW) g ∘ₗ dualTensorHom k V W := by
  ext; simp [Module.Dual.transpose_apply]

end LinearHom
end Representation
