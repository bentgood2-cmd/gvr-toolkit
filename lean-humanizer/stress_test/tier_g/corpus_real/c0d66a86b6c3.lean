import Mathlib.CategoryTheory.Limits.Types.Pushouts

universe u
namespace CategoryTheory.Limits.Types
variable {S X₁ X₂ : Type u} (f : S ⟶ X₁) (g : S ⟶ X₂)
namespace Pushout
variable {f g}
variable (f g)
end Pushout
variable {f g}
section
variable {X₁ X₂ X₃ X₄ X₅ : Type u} {t : X₁ ⟶ X₂} {r : X₂ ⟶ X₄}
  {l : X₁ ⟶ X₃} {b : X₃ ⟶ X₄}

theorem lhs_isPushout_of_isPullback_of_mono {k : X₄ ⟶ X₅}
    {r' : X₂ ⟶ X₅} {b' : X₃ ⟶ X₅} (h₁ : IsPullback t l r' b')
    (facr : r ≫ k = r') (facb : b ≫ k = b') [Mono r'] [Mono k]
    (h₂ : Set.range r ⊔ Set.range b = Set.univ)
    (H : ∀ (x₃ y₃ : X₃) (_ : x₃ ∉ Set.range l) (_ : y₃ ∉ Set.range l),
      b' x₃ = b' y₃ → x₃ = y₃) :
    IsPushout t l r b := by
  obtain ⟨φ, hφ₁, hφ₂⟩ := pushout.exists_desc t l r b
    (by simp only [← cancel_mono k, Category.assoc, facr, facb, h₁.w])
  have := mono_of_isPushout_of_isPullback (IsPushout.of_hasPushout t l) h₁
    (k := φ ≫ k) (by cat_disch) (by cat_disch) H
  have : IsIso φ := by
    rw [isIso_iff_bijective]
    refine ⟨(mono_iff_injective _).1 (mono_of_mono φ k), fun x₄ ↦ ?_⟩
    have hx₄ := Set.mem_univ x₄
    simp only [← h₂, Set.mem_union, Set.mem_range] at hx₄
    obtain (⟨x₂, rfl⟩ | ⟨x₃, rfl⟩) := hx₄
    · exact ⟨_, congr($hφ₁ x₂)⟩
    · exact ⟨_, congr($hφ₂ x₃)⟩
  exact IsPushout.of_iso (IsPushout.of_hasPushout t l)
    (Iso.refl _) (Iso.refl _) (Iso.refl _) (asIso φ) (by simp) (by simp)
    (by simpa) (by simpa)

end
end CategoryTheory.Limits.Types
