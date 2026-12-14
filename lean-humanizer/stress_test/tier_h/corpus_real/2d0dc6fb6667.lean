import Mathlib.Data.Finset.Erase

open Multiset
universe u
variable {α : Type*}
namespace Finset
attribute [local trans] Subset.trans Superset.trans
section Erase
variable [DecidableEq α] {s t : Finset α} {a b : α}

theorem lhs_eq_of_mem_of_notMem_erase (hs : b ∈ s) (hsa : b ∉ s.erase a) : b = a := by grind

end Erase
end Finset
