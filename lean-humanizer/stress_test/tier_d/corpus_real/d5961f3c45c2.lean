import Mathlib.GroupTheory.PushoutI

namespace Monoid
open CoprodI Subgroup Coprod Function List
variable {ι : Type*} {G : ι → Type*} {H : Type*} {K : Type*} [Monoid K]
namespace PushoutI
section Monoid
variable [∀ i, Monoid (G i)] [Monoid H] {φ : ∀ i, H →* G i}
end Monoid
variable [∀ i, Group (G i)] [Group H] {φ : ∀ i, H →* G i}
namespace NormalWord
variable (φ)
variable {φ}
variable {d : Transversal φ}
open Subgroup.IsComplement
variable [DecidableEq ι] [∀ i, DecidableEq (G i)]

theorem lhs_rcons_injective {i : ι} : Function.Injective (rcons (d := d) i) := by
  rintro ⟨⟨head₁, tail₁⟩, _⟩ ⟨⟨head₂, tail₂⟩, _⟩
  simp only [rcons, NormalWord.mk.injEq, EmbeddingLike.apply_eq_iff_eq,
    Word.Pair.mk.injEq, Pair.mk.injEq, and_imp]
  rintro h₁ rfl h₃
  rw [← equiv_fst_mul_equiv_snd (d.compl i) head₁,
      ← equiv_fst_mul_equiv_snd (d.compl i) head₂,
    h₁, h₃]
  simp

end NormalWord
end PushoutI
end Monoid
