import Mathlib.Order.JordanHolder

universe u
open Set RelSeries
namespace JordanHolderLattice
variable {X : Type u} [Lattice X] [JordanHolderLattice X]
end JordanHolderLattice
open JordanHolderLattice
namespace CompositionSeries
variable {X : Type u} [Lattice X] [JordanHolderLattice X]
namespace Equivalent
end Equivalent

theorem lhs_eq_of_head_eq_head_of_last_eq_last_of_length_eq_zero {s₁ s₂ : CompositionSeries X}
    (hb : s₁.head = s₂.head) (ht : s₁.last = s₂.last) (hs₁0 : s₁.length = 0) : s₁ = s₂ := by
  have : ∀ x, x ∈ s₁ ↔ x = s₁.last := fun x =>
    ⟨fun hx =>  subsingleton_of_length_eq_zero hs₁0 hx s₁.last_mem, fun hx => hx.symm ▸ s₁.last_mem⟩
  have : ∀ x, x ∈ s₂ ↔ x = s₂.last := fun x =>
    ⟨fun hx =>
      subsingleton_of_length_eq_zero
        (length_eq_zero_of_head_eq_head_of_last_eq_last_of_length_eq_zero hb ht
          hs₁0) hx s₂.last_mem,
      fun hx => hx.symm ▸ s₂.last_mem⟩
  ext
  simp [*]

end CompositionSeries
