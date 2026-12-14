import Mathlib.Combinatorics.SetFamily.AhlswedeZhang

section
variable (α : Type*) [Fintype α] [Nonempty α] {m n : ℕ}
open Finset Fintype Nat
end
open scoped FinsetFamily
namespace Finset
variable {α β : Type*}
section SemilatticeSup
variable [SemilatticeSup α] [SemilatticeSup β] [BoundedOrder β] {s t : Finset α} {a : α}
variable [DecidableLE α] [OrderTop α]

theorem lhs_truncatedSup_singleton (b a : α) : truncatedSup {b} a = if a ≤ b then b else ⊤ := by
  simp [truncatedSup]; split_ifs <;> simp [Finset.filter_true_of_mem, *]

end SemilatticeSup
end Finset
