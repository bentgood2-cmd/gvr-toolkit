import Mathlib.CategoryTheory.Groupoid.Subgroupoid

namespace CategoryTheory
open Set Groupoid
universe u v
variable {C : Type u} [Groupoid C]
namespace Subgroupoid
variable (S : Subgroupoid C)
section GeneratedSubgroupoid
variable (X : ∀ c d : C, Set (c ⟶ d))
end GeneratedSubgroupoid
section Hom
variable {D : Type*} [Groupoid D] (φ : C ⥤ D)

theorem lhs_mem_im_iff (hφ : Function.Injective φ.obj) {c d : D} (f : c ⟶ d) :
    f ∈ (im φ hφ).arrows c d ↔
      ∃ (a b : C) (g : a ⟶ b) (ha : φ.obj a = c) (hb : φ.obj b = d),
        f = eqToHom ha.symm ≫ φ.map g ≫ eqToHom hb := by
  convert! Map.arrows_iff φ hφ ⊤ f; simp only [Top.top, mem_univ, exists_true_left]

end Hom
end Subgroupoid
end CategoryTheory
