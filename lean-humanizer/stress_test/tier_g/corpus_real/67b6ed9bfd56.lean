import Mathlib.Computability.DFA

universe u v
open scoped Computability
namespace DFA
variable {α : Type u} {σ : Type v} (M : DFA α σ)

theorem lhs_mem_acceptsFrom {s : σ} {x : List α} :
    x ∈ M.acceptsFrom s ↔ M.evalFrom s x ∈ M.accept := by rfl

end DFA
