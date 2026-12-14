import Mathlib.Logic.Relation

open Function
variable {α β γ δ ε ζ : Type*}
section NeImp
variable {r : α → α → Prop}
end NeImp
section Comap
variable {r : β → β → Prop}
end Comap
namespace Relation
section Comp
variable {r : α → β → Prop} {p : β → γ → Prop} {q : γ → δ → Prop}
local infixr:80 " ∘r " => Relation.Comp
end Comp
section Fibration
variable (rα : α → α → Prop) (rβ : β → β → Prop) (f : α → β)
variable {rα rβ}
end Fibration
section Map
variable {r : α → β → Prop} {s : γ → δ → Prop} {f : α → γ} {g : β → δ} {c : γ} {d : δ}
end Map
variable {r : α → α → Prop} {a b c : α}
namespace ReflGen
end ReflGen
namespace SymmGen
end SymmGen
namespace ReflTransGen

theorem lhs_cases_head (h : ReflTransGen r a b) : a = b ∨ ∃ c, r a c ∧ ReflTransGen r c b := by
  induction h using Relation.ReflTransGen.head_induction_on <;> grind

end ReflTransGen
end Relation
