import Mathlib.Algebra.Homology.HomologicalComplex

universe v u
open CategoryTheory CategoryTheory.Category CategoryTheory.Limits
variable {ι : Type*}
variable (V : Type u) [Category.{v} V] [HasZeroMorphisms V]
namespace HomologicalComplex
variable {V} {c : ComplexShape ι}
end HomologicalComplex
namespace ChainComplex
end ChainComplex
namespace CochainComplex
end CochainComplex
namespace HomologicalComplex
variable {V}
variable {c : ComplexShape ι} (C : HomologicalComplex V c)
section
attribute [local simp] id comp
end

theorem lhs_hom_ext {C D : HomologicalComplex V c} (f g : C ⟶ D)
    (h : ∀ i, f.f i = g.f i) : f = g := by
  apply Hom.ext
  funext
  apply h

end HomologicalComplex
