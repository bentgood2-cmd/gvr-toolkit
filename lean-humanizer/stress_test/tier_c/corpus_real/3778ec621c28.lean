import Mathlib.CategoryTheory.Triangulated.Opposite.Basic

namespace CategoryTheory
open Category Limits Preadditive ZeroObject
variable (C : Type*) [Category* C]
namespace Pretriangulated
variable [HasShift C ℤ]
namespace Opposite
end Opposite
open Pretriangulated.Opposite
variable {C}

theorem lhs_opShiftFunctorEquivalence_counitIso_hom_app (X : Cᵒᵖ) (n m : ℤ) (hnm : n + m = 0 := by lia) :
    (opShiftFunctorEquivalence C n).counitIso.hom.app X =
      (shiftFunctorOpIso C n m hnm).hom.app (Opposite.op (X.unop⟦n⟧)) ≫
        ((shiftFunctorCompIsoId C n m hnm).inv.app X.unop).op
        := by
  obtain rfl : m = -n := by lia
  simp [opShiftFunctorEquivalence]

end Pretriangulated
end CategoryTheory
