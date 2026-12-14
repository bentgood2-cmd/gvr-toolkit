import Mathlib.FieldTheory.SeparableDegree

open Module Polynomial IntermediateField Field
noncomputable section
universe u v w
variable (F : Type u) (E : Type v) [Field F] [Field E] [Algebra F E]
variable (K : Type w) [Field K] [Algebra F K]
namespace Field
end Field
namespace IntermediateField
section Tower
variable {F}
variable [Algebra E K] [IsScalarTower F E K]
end Tower
end IntermediateField
namespace Field
end Field
namespace Polynomial
variable {F E}
variable (f : F[X])

theorem lhs_natSepDegree_X_pow_char_pow_sub_C (q : ℕ) [ExpChar F q] (n : ℕ) (y : F) :
    (X ^ q ^ n - C y).natSepDegree = 1 := by
  rw [← expand_X, ← expand_C (q ^ n), ← map_sub, natSepDegree_expand, natSepDegree_X_sub_C]

end Polynomial
end
