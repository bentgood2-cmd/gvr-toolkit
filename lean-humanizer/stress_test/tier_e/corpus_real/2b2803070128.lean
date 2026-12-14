import Mathlib.Data.Set.Image

universe u v
open Function Set
namespace Set
variable {α β γ : Type*} {ι : Sort*}
section Preimage
variable {f : α → β} {g : β → γ}
end Preimage
section Image
variable {f : α → β} {s t : Set α}
end Image
section Range
variable {f : ι → α} {s t : Set α}
end Range
section Subsingleton
variable {s : Set α} {f : α → β}
end Subsingleton
end Set
namespace Function
variable {α β : Type*} {ι : Sort*} {f : α → β}
open Set
end Function
namespace EquivLike
variable {ι ι' : Sort*} {E : Type*} [EquivLike E ι ι']
end EquivLike
namespace Subtype
variable {α : Type*}

theorem lhs_preimage_coe_self_inter (s t : Set α) :
    ((↑) : s → α) ⁻¹' (s ∩ t) = ((↑) : s → α) ⁻¹' t := by
  rw [preimage_coe_eq_preimage_coe_iff, ← inter_assoc, inter_self]

end Subtype
