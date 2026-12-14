import Mathlib.Data.Finset.Grade

open scoped Finset
open Order
variable {α : Type*}
namespace Multiset
variable {s t : Multiset α} {a : α}
end Multiset
namespace Finset
variable {s t : Finset α} {a : α}
section DecidableEq
variable [DecidableEq α]

theorem lhs_covBy_iff_exists_erase : s ⋖ t ↔ ∃ a ∈ t, t.erase a = s := by
  simp only [← coe_covBy_coe, Set.covBy_iff_exists_sdiff_singleton, ← coe_inj, coe_erase, mem_coe]

end DecidableEq
end Finset
