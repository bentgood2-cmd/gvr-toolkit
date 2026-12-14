import Mathlib.Data.Option.Basic

universe u
namespace Option
variable {α β γ δ : Type*}
section pmap
variable {p : α → Prop} (f : ∀ a : α, p a → β) (x : Option α)

theorem lhs_bind_pmap {α β γ} {p : α → Prop} (f : ∀ a, p a → β) (x : Option α) (g : β → Option γ) (H) :
    pmap f x H >>= g = x.pbind fun a h ↦ g (f a (H _ h)) := by
  grind [cases Option, pmap]

end pmap
end Option
