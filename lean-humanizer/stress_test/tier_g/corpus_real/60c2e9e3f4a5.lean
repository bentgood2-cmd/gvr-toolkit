import Mathlib.Algebra.Group.Subgroup.Defs

open Function
open scoped Int
variable {G : Type*} [Group G] {A : Type*} [AddGroup A]
section SubgroupClass
namespace HasMemOrInvMem
variable {S G : Type*} [Inv G] [SetLike S G] (s : S) [HasMemOrInvMem s]
end HasMemOrInvMem
variable {M S : Type*} [DivInvMonoid M] [SetLike S M] [hSM : SubgroupClass S M] {H K : S}
variable [SetLike S G] [SubgroupClass S G]
namespace InvMemClass
end InvMemClass
namespace SubgroupClass
variable (H)
variable {H}

theorem lhs_inclusion_right [LE S] [IsConcreteLE S G] (h : H ≤ K) (x : K) (hx : (x : G) ∈ H) :
    inclusion h ⟨x, hx⟩ = x := by
  cases x
  rfl

end SubgroupClass
end SubgroupClass
