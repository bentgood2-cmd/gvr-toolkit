import Mathlib.Algebra.Lie.TraceForm

variable (R K L M : Type*) [CommRing R] [LieRing L] [LieAlgebra R L]
  [AddCommGroup M] [Module R M] [LieRingModule L M] [LieModule R L M]
local notation "φ" => LieModule.toEnd R L M
open LinearMap (trace)
open Set Module
namespace LieModule
attribute [local instance 100] LieRing.ofAssociativeRing
open TensorProduct
variable [LieRing.IsNilpotent L] [IsDomain R]
end LieModule
namespace LieSubmodule
open LieModule (traceForm)
variable {R L M}
variable [Module.Free R M] [Module.Finite R M]
variable [IsDomain R] [IsPrincipalIdealRing R]
  (N : LieSubmodule R L M) (I : LieIdeal R L) (h : I ≤ N.idealizer) (x : L) {y : L} (hy : y ∈ I)
end LieSubmodule
section LieAlgebra
namespace LieIdeal
variable (I : LieIdeal R L)

theorem lhs_mem_killingCompl {x : L} :
    x ∈ I.killingCompl ↔ ∀ y ∈ I, killingForm R L y x = 0 := by
  rfl

end LieIdeal
end LieAlgebra
