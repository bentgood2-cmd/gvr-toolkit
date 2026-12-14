import Mathlib.Order.RelIso.Basic

open Function
universe u v w
variable {α β γ δ : Type*} {r : α → α → Prop} {s : β → β → Prop}
  {t : γ → γ → Prop} {u : δ → δ → Prop}
section
end
namespace RelHomClass
variable {F : Type*} [FunLike F α β]
end RelHomClass
namespace RelHom
end RelHom
namespace RelEmbedding

theorem lhs_toEmbedding_injective : Injective (toEmbedding : r ↪r s → (α ↪ β)) := by
  rintro ⟨f, -⟩ ⟨g, -⟩; simp

end RelEmbedding
