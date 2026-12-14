import Mathlib.RepresentationTheory.Coinvariants

open scoped MonoidAlgebra
universe w w' u u' v v'
namespace Representation
variable {k G V W X : Type*} [CommRing k] [Monoid G] [AddCommGroup V] [Module k V]
  [AddCommGroup W] [Module k W] [AddCommGroup X] [Module k X]
  (ρ : Representation k G V) (τ : Representation k G W) (υ : Representation k G X)
namespace Coinvariants
variable {ρ}
variable (ρ)
variable {ρ τ}
end Coinvariants
section
open Coinvariants
variable {k G V : Type*} [CommRing k] [Group G] [AddCommGroup V] [Module k V]
variable (ρ : Representation k G V) (S : Subgroup G) [S.Normal]
end
section Finsupp
open Finsupp Coinvariants
variable {k G V : Type*} [CommRing k] [Group G] [AddCommGroup V] [Module k V]
  (ρ : Representation k G V) (α : Type*)
variable {ρ α}
end Finsupp
section TensorProduct
open Coinvariants Finsupp
variable {k G V W : Type*} [CommRing k] [Group G] [AddCommGroup V] [Module k V]
  [AddCommGroup W] [Module k W] (ρ : Representation k G V) (τ : Representation k G W)
end TensorProduct
end Representation
namespace Rep
open CategoryTheory Representation
variable {k : Type u} {G : Type v} [CommRing k]
noncomputable section
variable [Group G] (A : Rep.{w} k G) (S : Subgroup G) [S.Normal]
end
variable (k G) [Monoid G] (A B : Rep.{w} k G)
variable {k G A B}
variable (k G)

theorem lhs_coinvariantsAdjunction_homEquiv_symm_apply_hom {X : Rep.{w} k G} {Y : ModuleCat k}
    (f : X ⟶ (trivialFunctor k G).obj Y) :
    ((coinvariantsAdjunction k G).homEquiv X Y).symm f = desc f := by
  ext
  simp [coinvariantsAdjunction, Adjunction.homEquiv_symm_apply]

end Rep
