import Mathlib.Algebra.Homology.ShortComplex.ShortExact

namespace CategoryTheory
open Category Limits ZeroObject
variable {C D : Type*} [Category* C] [Category* D]
namespace ShortComplex
section
variable [HasZeroMorphisms C] [HasZeroMorphisms D]
  (S : ShortComplex C) {S₁ S₂ : ShortComplex C}
variable {S}
variable (S)
variable {S}

theorem ShortExact.lhs_map_of_exact (hS : S.ShortExact)
    (F : C ⥤ D) [F.PreservesZeroMorphisms] [PreservesFiniteLimits F]
    [PreservesFiniteColimits F] : (S.map F).ShortExact := by
  have := hS.mono_f
  have := hS.epi_g
  exact hS.map F

end
end ShortComplex
end CategoryTheory
