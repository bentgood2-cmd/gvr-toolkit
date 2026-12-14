import Init.Internal.Order.Basic

universe u v w
namespace Lean.Order
section PartialOrder
variable {α  : Sort u} [PartialOrder α]
end PartialOrder
section CCPO
open PartialOrder
open  CCPO
variable {α  : Sort u} [CCPO α]
end CCPO
section CompleteLattice
open PartialOrder CompleteLattice
variable {α  : Sort u} [CompleteLattice α]
end CompleteLattice
section monotone
variable {α : Sort u} [PartialOrder α]
variable {β : Sort v} [PartialOrder β]
end monotone
section admissibility
variable {α : Sort u} [CCPO α]
open PartialOrder CCPO
end admissibility
section lattice_fix
open PartialOrder CompleteLattice
variable {α  : Sort u} [CompleteLattice α]
variable {c : α → Prop}

theorem lhs_lfp_fix {f : α → α} (hm : monotone f) :
  lfp f = f (lfp f) := by
  apply rel_antisymm
  . apply lfp_postfixed
    exact hm
  . apply lfp_prefixed
    exact hm

end lattice_fix
end Lean.Order
