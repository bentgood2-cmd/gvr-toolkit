import Mathlib.LinearAlgebra.Semisimple

open Set Function Polynomial
variable {R M : Type*} [CommRing R] [AddCommGroup M] [Module R M]
namespace Module.End
section CommRing
variable (f : End R M)
variable {f}

theorem lhs_isSemisimple_iff :
    f.IsSemisimple ↔ ∀ p ∈ invtSubmodule f, ∃ q ∈ invtSubmodule f, IsCompl p q := by
  simp [isSemisimple_iff']

end CommRing
end Module.End
