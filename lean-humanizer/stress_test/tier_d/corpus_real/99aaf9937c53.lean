import Mathlib.Algebra.Group.Subgroup.Lattice

open Function
open scoped Int
variable {G : Type*} [Group G]
section mul_add
variable {A : Type*} [AddGroup A]
end mul_add
namespace Subgroup
variable (H K : Subgroup G)
variable {k : Set G}
open Set

theorem lhs_isMulCommutative_iSup {ι : Sort*} [Nonempty ι]
    {S : ι → Subgroup G} [hS : ∀ i, IsMulCommutative (S i)]
    (dir : Directed (· ≤ ·) S) : IsMulCommutative (⨆ i, S i : Subgroup G) := by
  refine .of_setLike_mul_comm ?_
  simp_rw [← SetLike.mem_coe, coe_iSup_of_directed dir, Set.mem_iUnion,
    SetLike.mem_coe, forall_exists_index]
  intro a i ha b j hb
  obtain ⟨k, hik, hjk⟩ := dir i j
  exact setLike_mul_comm (hik ha) (hjk hb)

end Subgroup
