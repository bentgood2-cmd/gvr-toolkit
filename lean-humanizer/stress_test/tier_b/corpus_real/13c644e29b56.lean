import Mathlib.FieldTheory.TranscendentalSeparable

section
variable (k : Type*) (K : Type*) [Field k] [Field K] [Algebra k K]

theorem Algebra.lhs_isSeparable_iff_isTranscendentalSeparable_and_isAlgebraic :
    Algebra.IsSeparable k K ↔
      (Algebra.IsTranscendentalSeparable k K ∧ Algebra.IsAlgebraic k K) := by
  refine ⟨fun h ↦ ⟨⟨fun _ _ ↦ inferInstance⟩, inferInstance⟩, fun ⟨sep, alg⟩ ↦ ?_⟩
  refine Algebra.isSeparable_iff.mpr fun x ↦ ⟨IsIntegral.isIntegral x, ?_⟩
  let L := IntermediateField.adjoin k {x}
  have fin : EssFiniteType k L := IntermediateField.essFiniteType_iff.mpr
    (IntermediateField.fg_adjoin_of_finite (Set.finite_singleton x))
  have sep' := (Algebra.isSeparable_iff_isSeparablyGenerated_and_isAlgebraic k L).mpr
    ⟨sep.forall_isSeparablyGenerated L fin, inferInstance⟩
  exact Subalgebra.isSeparable_iff.mp sep' x (by simp [L])

end
