import Mathlib.NumberTheory.NumberField.Completion.InfinitePlace

noncomputable section
namespace NumberField.InfinitePlace
open NumberField.ComplexEmbedding AbsoluteValue.Completion
variable {K : Type*} [Field K] (v : InfinitePlace K)
namespace Completion

theorem lhs_subfield_ne_real_of_isComplex {v : InfinitePlace K} (hv : IsComplex v) :
    (extensionEmbedding v).fieldRange ≠ Complex.ofRealHom.fieldRange := by
  contrapose hv
  simp only [not_isComplex_iff_isReal, isReal_iff]
  ext x
  obtain ⟨r, hr⟩ := hv ▸ RingHom.mem_fieldRange_self (extensionEmbedding v) (x : v.Completion)
  rw [extensionEmbedding_coe, ← WithAbs.equiv_symm_apply, RingEquiv.apply_symm_apply] at hr
  simp [ComplexEmbedding.conjugate_coe_eq, ← hr, Complex.conj_ofReal]

end Completion
end NumberField.InfinitePlace
end
