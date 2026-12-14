import Mathlib.LinearAlgebra.LinearIndependent.Lemmas

noncomputable section
open Function Module Set Submodule
universe u' u
variable {ι : Type u'} {ι' : Type*} {R : Type*} {K : Type*} {s : Set ι}
variable {M : Type*} {M' : Type*} {V : Type u}
section Semiring
variable {v : ι → M}
variable [Semiring R] [AddCommMonoid M] [AddCommMonoid M']
variable [Module R M] [Module R M']
variable (R) (v)
variable {R v}
section Indexed
end Indexed
section repr
variable (hv : LinearIndependent R v)
end repr
section union
open LinearMap Finsupp
end union
section Maximal
universe v w
variable (R)
end Maximal
end Semiring
section Module
variable {v : ι → M}
variable [Ring R] [AddCommGroup M] [AddCommGroup M']
variable [Module R M] [Module R M']
section Pair
variable {x y : M}
variable {S : Type*} [CommRing S] [IsDomain S] [Module S R] [Module S M]
  [SMulCommClass S R M] [IsScalarTower S R M] [IsTorsionFree S R]
  (a b c d : S)
end Pair
end Module
section Module
variable {v : ι → M}
variable [Ring R] [AddCommGroup M] [AddCommGroup M']
variable [Module R M] [Module R M']
open LinearMap
end Module
section Module
variable [DivisionRing K] [AddCommGroup V] [Module K V]
variable {v : ι → V} {s t : Set V} {x y : V}
open Submodule

theorem LinearIndepOn.lhs_insert {s : Set ι} {x : ι} (hs : LinearIndepOn K v s)
    (hx : v x ∉ span K (v '' s)) : LinearIndepOn K v (insert x s) := by
  rw [← union_singleton]
  have x0 : v x ≠ 0 := fun h => hx (h ▸ zero_mem _)
  apply hs.union (LinearIndepOn.singleton x0)
  rwa [image_singleton, disjoint_span_singleton' x0]

end Module
end
