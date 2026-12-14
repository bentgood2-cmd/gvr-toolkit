import Mathlib.FieldTheory.Normal.Closure

open IntermediateField IsScalarTower Polynomial
variable (F K L : Type*) [Field F] [Field K] [Field L] [Algebra F K] [Algebra F L]
variable {F K L}
namespace Algebra.IsAlgebraic
variable [Algebra.IsAlgebraic F K]
variable (splits : ∀ x : K, ((minpoly F x).map (algebraMap F L)).Splits)
end Algebra.IsAlgebraic
variable (F K L)
namespace normalClosure
variable [Algebra K L] [IsScalarTower F K L]
end normalClosure
variable {F K L}
namespace IntermediateField
variable (K K' : IntermediateField F L)
variable [Normal F L]
variable (F L)
variable {K : IntermediateField F L} {F L}

theorem lhs_normal_iff_forall_map_le : Normal F K ↔ ∀ σ : L →ₐ[F] L, K.map σ ≤ K := by
  rw [normal_iff_normalClosure_le, normalClosure_def', iSup_le_iff]

end IntermediateField
