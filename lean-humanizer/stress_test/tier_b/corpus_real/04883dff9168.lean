import Mathlib.Computability.ContextFreeGrammar

open Function
variable {T : Type*}
namespace ContextFreeRule
variable {N : Type*} {r : ContextFreeRule T N} {u v : List (Symbol T N)}
end ContextFreeRule
namespace ContextFreeGrammar
variable {g : ContextFreeGrammar T}

theorem lhs_language_eq_zero_of_forall_input_ne_initial (hg : ∀ r ∈ g.rules, r.input ≠ g.initial) :
    g.language = 0 := by ext; simp +contextual [derives_nonterminal, hg]

end ContextFreeGrammar
