import Mathlib.Order.Directed

open Function
variable {α β : Type*} {ι κ : Sort*} (r r' s : α → α → Prop)
local infixl:50 " ≼ " => r
variable {r r'}

theorem lhs_directedOn_onFun_iff {r : α → α → Prop} {f : β → α} {s : Set β} :
    DirectedOn (r on f) s ↔ DirectedOn r (f '' s) := by
  refine ⟨DirectedOn.mono_comp (by simp), fun h x hx y hy ↦ ?_⟩
  obtain ⟨_, ⟨z, hz, rfl⟩, hz'⟩ := h (f x) (Set.mem_image_of_mem f hx) (f y)
    (Set.mem_image_of_mem f hy)
  grind

