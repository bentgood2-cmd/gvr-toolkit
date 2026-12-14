import Mathlib.Algebra.Category.ModuleCat.Ext.Baer

universe u v
variable {R : Type u} [Ring R]
open CategoryTheory Abelian
namespace ModuleCat

theorem lhs_ext_quotient_one_subsingleton_iff [Small.{v} R] (M : ModuleCat.{v} R) (I : Ideal R) :
    Subsingleton (Ext ↧(Shrink.{v} (R ⧸ I)) M 1) ↔
    ∀ g : I →ₗ[R] M, ∃ g' : R →ₗ[R] M,
      ∀ (x : R) (mem : x ∈ I), g' x = g ⟨x, mem⟩ := by
  -- The short complex `I → R → R ⧸ I`, with all three terms moved into universe `v`.
  -- This avoids universe issues when comparing it with `Ext` in `ModuleCat.{v} R`.
  have exact : Function.Exact I.subtype I.mkQ := LinearMap.exact_subtype_mkQ I
  let S := ModuleCat.shortComplexOfConj (Shrink.linearEquiv R I) (Shrink.linearEquiv R R)
    (Shrink.linearEquiv R (R ⧸ I)) _ _ exact.linearMap_comp_eq_zero
  -- The complex `I → R → R ⧸ I` is short exact, after shrinking universes.
  have S_exact : S.ShortExact :=
    ModuleCat.shortComplexOfConj_shortExact _ _ _ _ _ exact I.subtype_injective I.mkQ_surjective
  rw [Ext.one_subsingleton_iff_of_projective M S S_exact (by dsimp [S]; infer_instance)]
  -- Reduce the vanishing of `Ext (R ⧸ I) M 1` to surjectivity of
  -- `Ext R M 0 → Ext I M 0`, keeping track of the universe-shrinking equivalences.
  refine ⟨fun h ↦ fun g ↦ ?_, fun h ↦ fun e ↦ ?_⟩
  · -- Interpret `g` as an element of `Ext I M 0` and lift it across `Ext R M 0 → Ext I M 0`.
    obtain ⟨f', hf'⟩ := h
      (Ext.mk₀ (ModuleCat.ofHom (g.comp (Shrink.linearEquiv R I).toLinearMap)))
    rw [Ext.bilinearComp_apply_apply, ← Ext.mk₀_addEquiv₀_apply f',
      Ext.mk₀_comp_mk₀] at hf'
    use (Ext.addEquiv₀ f').hom.comp (Shrink.linearEquiv R R).symm.toLinearMap
    intro x hx
    have := congr($((Ext.mk₀_bijective _ _).1 hf') ((Shrink.linearEquiv R I).symm ⟨x, hx⟩))
    simpa [S]
  · -- Conversely, extend the map represented by `e` and turn the extension back into `Ext⁰`.
    obtain ⟨g', hg'⟩ := h
      ((Ext.addEquiv₀ e).hom.comp (Shrink.linearEquiv R I).symm.toLinearMap)
    use Ext.mk₀ (ModuleCat.ofHom (g'.comp (Shrink.linearEquiv R R).toLinearMap))
    rw [Ext.bilinearComp_apply_apply, Ext.mk₀_comp_mk₀, ← Ext.mk₀_addEquiv₀_apply e]
    congr
    ext x
    simp_all [S]

end ModuleCat
