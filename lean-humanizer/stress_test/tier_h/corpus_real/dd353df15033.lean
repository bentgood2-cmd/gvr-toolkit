import Mathlib.Algebra.Homology.ShortComplex.Exact

namespace CategoryTheory
open Category Limits ZeroObject Preadditive
variable {C D : Type*} [Category* C] [Category* D]
namespace ShortComplex
section
variable
  [HasZeroMorphisms C] [HasZeroMorphisms D] (S : ShortComplex C) {S₁ S₂ : ShortComplex C}
variable {S}
variable (S)
variable {S}
variable (S)
variable {S}
variable (S)
variable {S}
variable (S)
variable {S}
variable (S)
variable {S}
variable (S)
variable {S}
end
section Preadditive
variable [Preadditive C] [Preadditive D] (S : ShortComplex C)
variable {S}
variable (S)
variable {S}

theorem Exact.lhs_epi_f (hS : S.Exact) (hg : S.g = 0) : Epi S.f := by
  have := hS.hasHomology
  have := hS.mono_fromOpcycles
  have : S.pOpcycles = 0 := by rw [← cancel_mono S.fromOpcycles, zero_comp, p_fromOpcycles, hg]
  apply Preadditive.epi_of_cancel_zero
  intro A x₂ hx₂
  rw [← S.p_descOpcycles x₂ hx₂, this, zero_comp]

end Preadditive
end ShortComplex
end CategoryTheory
