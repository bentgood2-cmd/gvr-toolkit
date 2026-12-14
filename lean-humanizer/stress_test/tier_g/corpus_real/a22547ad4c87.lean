import Mathlib.Order.ModularLattice

open Set
variable {α : Type*}
section WeakUpperModular
variable [Lattice α] [IsWeakUpperModularLattice α] {a b : α}
end WeakUpperModular
section UpperModular
variable [Lattice α] [IsUpperModularLattice α] {a b : α}
end UpperModular
section IsModularLattice
variable [Lattice α] [IsModularLattice α]
variable {x y z : α}
end IsModularLattice
namespace IsCompl
variable [Lattice α] [BoundedOrder α] [IsModularLattice α]
end IsCompl
namespace DistribLattice
end DistribLattice
namespace Disjoint
variable {a b c : α}

theorem lhs_disjoint_sup_left_of_disjoint_sup_right [Lattice α] [OrderBot α]
    [IsModularLattice α] (h : Disjoint b c) (hsup : Disjoint a (b ⊔ c)) :
    Disjoint (a ⊔ b) c := by
  rw [disjoint_comm, sup_comm]
  apply Disjoint.disjoint_sup_right_of_disjoint_sup_left h.symm
  rwa [sup_comm, disjoint_comm] at hsup

end Disjoint
