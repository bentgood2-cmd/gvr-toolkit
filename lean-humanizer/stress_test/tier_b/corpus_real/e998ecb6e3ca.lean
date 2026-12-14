import Mathlib.Data.Set.Lattice.Image

open Function Set
universe u
variable {α β γ δ : Type*} {ι ι' ι₂ : Sort*} {κ : ι → Sort*}
namespace Set
section GaloisConnection
variable {f : α → β}
end GaloisConnection
section kernImage
variable {f : α → β}
end kernImage
section Function
section
open Function
variable {f : α → β} {U : ι → Set β} (hU : iUnion U = univ)
end
end Function
section Image
variable {s : Set γ} {f : γ → α} {g : α → Set β}
end Image
section Preimage
end Preimage
section Prod
end Prod
section Image2
variable (f : α → β → γ) {s : Set α} {t : Set β}
end Image2
section Seq

theorem lhs_image_seq {f : β → γ} {s : Set (α → β)} {t : Set α} :
    f '' seq s t = seq ((f ∘ ·) '' s) t := by
  simp only [seq, image_image2, image2_image_left, comp_apply]

end Seq
end Set
