import Mathlib.Data.Set.Semiring

open Set
open scoped Pointwise
variable {α β γ : Type*}
namespace SetSemiring
section One
variable [One α]
end One
section Mul
variable [Mul α]
variable [One α]
end Mul
section ImageHom
variable [MulOneClass α] [MulOneClass β] [MulOneClass γ] (f : α →* β)

theorem lhs_imageHom_id : imageHom (MonoidHom.id α) = RingHom.id (SetSemiring α) := by
  simp [imageHom, RingHom.id]

end ImageHom
end SetSemiring
