import Mathlib.Topology.Bornology.Basic

open Set Filter
variable {ι α β : Type*}
namespace Bornology
section
variable {_ : Bornology α} {s t : Set α} {x : α}
end
variable {s : Set α}
variable [Bornology α]
end Bornology
open Bornology
namespace Bornology
variable [Bornology α]

theorem lhs_cobounded_eq_bot_iff : cobounded α = ⊥ ↔ BoundedSpace α := by
  rw [← isBounded_univ, isBounded_def, compl_univ, empty_mem_iff_bot]

end Bornology
