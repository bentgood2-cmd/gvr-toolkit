import Mathlib.Data.Option.NAry

universe u
open Function
namespace Option
attribute [local grind cases] Option
variable {α β γ δ : Type*} {f : α → β → γ} {a : Option α} {b : Option β} {c : Option γ}
variable {α' β' δ' ε ε' : Type*}

theorem lhs_map_map₂_right_anticomm {f : α → β' → γ} {g : β → β'} {f' : β → α → δ} {g' : δ → γ}
    (h_right_anticomm : ∀ a b, f a (g b) = g' (f' b a)) :
    map₂ f a (b.map g) = (map₂ f' b a).map g' := by grind

end Option
