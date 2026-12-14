import Mathlib.Computability.Language

open List Set
open scoped Computability
universe v
variable {α β γ : Type*}
namespace Language
variable {l m : Language α} {a b x : List α}

theorem lhs_mem_one (x : List α) : x ∈ (1 : Language α) ↔ x = [] := by rfl

end Language
