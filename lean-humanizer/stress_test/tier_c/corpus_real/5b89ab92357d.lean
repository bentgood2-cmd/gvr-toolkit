import Mathlib.Data.Finset.BooleanAlgebra

open Function
universe u v
variable {α β : Type*}
namespace Finset
variable {s t : Finset α}
section Fintypeα
variable [Fintype α]
section BooleanAlgebra
variable [DecidableEq α] {a : α}
open symmDiff

theorem lhs_mem_bihimp_iff : a ∈ s ⇔ t ↔ (a ∈ s ↔ a ∈ t) := by simp [bihimp, iff_def']

end BooleanAlgebra
end Fintypeα
end Finset
