import Mathlib.Algebra.Homology.Embedding.Extend

open CategoryTheory Category Limits ZeroObject
variable {ι ι' : Type*} {c : ComplexShape ι} {c' : ComplexShape ι'}
namespace HomologicalComplex
variable {C : Type*} [Category* C] [HasZeroObject C]
section
variable [HasZeroMorphisms C] (K L M : HomologicalComplex C c)
  (φ : K ⟶ L) (φ' : L ⟶ M) (e : c.Embedding c')
namespace extend
variable {K L}
end extend
variable {K L M}
variable (K L M)

theorem lhs_extendMap_id : extendMap (𝟙 K) e = 𝟙 _ := by
  ext
  simpa using extendMap_id_f _ _ _

end
end HomologicalComplex
