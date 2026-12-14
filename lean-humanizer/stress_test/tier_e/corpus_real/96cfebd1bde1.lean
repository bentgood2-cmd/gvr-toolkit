import Mathlib.Data.Set.Restrict

variable {α β γ : Type*} {ι : Sort*} {π : α → Type*}
open Equiv.Perm Function
namespace Set
section domRestrict
variable {s : Set α} {f₁ f₂ : α → β}
end domRestrict
variable {s : Set α} {t : Set β} {p : Set γ} {f : α → β} {g : β → γ} {a : α} {b : β}
section MapsTo
end MapsTo
section
variable (t)

theorem lhs_image_val_preimage_restrictPreimage {u : Set t} :
    Subtype.val '' t.restrictPreimage f ⁻¹' u = f ⁻¹' Subtype.val '' u := by
  ext
  simp

end
end Set
