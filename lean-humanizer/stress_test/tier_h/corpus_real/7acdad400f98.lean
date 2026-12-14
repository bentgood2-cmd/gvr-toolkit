import Mathlib.Algebra.Homology.Opposite

noncomputable section
open Opposite CategoryTheory CategoryTheory.Limits
section
variable {V : Type*} [Category* V] [Abelian V]
end
namespace HomologicalComplex
variable {ι V : Type*} [Category* V] {c : ComplexShape ι}
section
variable [HasZeroMorphisms V]
variable (V c)
variable {V c}
section
variable (K : HomologicalComplex V c) (i : ι) [K.HasHomology i]
variable (j : ι)

theorem lhs_fromOpcycles_op_cyclesOpIso_inv :
    (K.fromOpcycles i j).op ≫ (K.cyclesOpIso i).inv = K.op.toCycles j i := by
  by_cases hij : c.Rel i j
  · obtain rfl := c.next_eq' hij
    exact (K.sc i).fromOpcycles_op_cyclesOpIso_inv
  · rw [K.op.toCycles_eq_zero hij, K.fromOpcycles_eq_zero hij, op_zero, zero_comp]

end
end
end HomologicalComplex
end
