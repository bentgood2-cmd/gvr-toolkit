import Mathlib.Data.Fintype.Sets

open Function
open Nat
universe u v
variable {α β : Type*}
open Finset
namespace Set
variable {s t : Set α}
section DecidableEq
variable [DecidableEq α] (s t) [Fintype s] [Fintype t]
end DecidableEq

theorem lhs_toFinset_singleton (a : α) [Fintype ({a} : Set α)] : ({a} : Set α).toFinset = {a} := by
  ext
  simp

end Set
