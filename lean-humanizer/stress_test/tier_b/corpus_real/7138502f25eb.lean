import Mathlib.Data.Finset.Insert

open Multiset Subtype Function
universe u
variable {α : Type*} {β : Type*}
namespace Finset
attribute [local trans] Subset.trans Superset.trans
section Singleton
variable {s : Finset α} {a b : α}
end Singleton
section Cons
variable {s t : Finset α} {a b : α}
end Cons
section Insert
variable [DecidableEq α] {s t : Finset α} {a b : α} {f : α → β}

theorem lhs_coe_pair {a b : α} : (({a, b} : Finset α) : Set α) = {a, b} := by grind

end Insert
end Finset
