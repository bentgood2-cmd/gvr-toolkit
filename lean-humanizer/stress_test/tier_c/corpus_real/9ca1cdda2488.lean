import Mathlib.FieldTheory.IntermediateField.Adjoin.Algebra

set_option doc.verso true
set_option doc.verso.suggestions false
open Module
namespace IntermediateField
section AdjoinDef
variable (F : Type*) [Field F] {E : Type*} [Field E] [Algebra F E] (S : Set E)
namespace algebraAdjoinAdjoin
end algebraAdjoinAdjoin
section FG
variable {F}
end FG
section AdjoinSimple
open Algebra
variable (α : E)
variable {F} {α}
section RingHom
variable {A B C : Type*} [Field A] [CommSemiring B] [Field C] [Algebra A B]
  [Algebra B C] [Algebra A C] [IsScalarTower A B C] (b : B)
end RingHom
section Supremum
variable {K L : Type*} [Field K] [Field L] [Algebra K L] (E1 E2 : IntermediateField K L)

theorem lhs_sup_toSubalgebra_of_isAlgebraic_right [Algebra.IsAlgebraic K E2] :
    (E1 ⊔ E2).toSubalgebra = E1.toSubalgebra ⊔ E2.toSubalgebra := by
  have : (adjoin E1 (E2 : Set L)).toSubalgebra = _ := adjoin_toSubalgebra_of_isAlgebraic fun x h ↦
    IsAlgebraic.tower_top _ (isAlgebraic_iff.mp (Algebra.IsAlgebraic.isAlgebraic (⟨x, h⟩ : E2)))
  apply_fun Subalgebra.restrictScalars K at this
  rw [← restrictScalars_toSubalgebra, restrictScalars_adjoin] at this
  -- TODO: rather than using `← coe_type_toSubalgebra` here, perhaps we should restate another
  -- version of `Algebra.restrictScalars_adjoin` for intermediate fields?
  simp only [← coe_type_toSubalgebra] at this
  rw [Algebra.restrictScalars_adjoin] at this
  exact this

end Supremum
end AdjoinSimple
end AdjoinDef
end IntermediateField
