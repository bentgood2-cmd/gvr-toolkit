import Mathlib.CategoryTheory.Sites.Localization

universe w
namespace CategoryTheory
variable {C : Type*} [Category* C] (J : GrothendieckTopology C) {A : Type*} [Category* A]
namespace GrothendieckTopology
section Adjunction
variable {G : (Cᵒᵖ ⥤ A) ⥤ Sheaf J A}
end Adjunction
section HasWeakSheafify
variable [HasWeakSheafify J A]
end HasWeakSheafify
end GrothendieckTopology

theorem Sieve.lhs_W_shrinkFunctor_ι_of_mem [LocallySmall.{w} C] {X : C} (S : Sieve X) (hS : S ∈ J X) :
    J.W (Sieve.shrinkFunctor.{w} S).ι := by
  intro Z hZ
  rw [isSheaf_iff_isSheaf_of_type] at hZ
  rw [← Presieve.isSheafFor_iff_bijective_shrinkFunctor_ι_comp]
  exact hZ _ hS

end CategoryTheory
