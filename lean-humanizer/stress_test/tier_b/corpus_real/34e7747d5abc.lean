import Mathlib.Data.Seq.Computation

set_option doc.verso true
set_option doc.verso.suggestions false
open Function
universe u v w
namespace Computation
variable {α : Type u} {β : Type v} {γ : Type w}
section Bisim
variable (R : Computation α → Computation α → Prop)
local infixl:50 " ~ " => R
end Bisim
section get
variable (s : Computation α) [h : Terminates s]
end get

theorem lhs_orElse_empty (c : Computation α) : (c <|> empty α) = c := by
  apply eq_of_bisim (fun c₁ c₂ => (c₂ <|> empty α) = c₁) _ rfl
  intro s' s h; rw [← h]
  induction s using recOn with rw [think_empty]
  | pure s => simp
  | think s => simp only [BisimO, orElse_think, destruct_think]; rw [← think_empty]

end Computation
