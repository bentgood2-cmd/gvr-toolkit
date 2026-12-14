import Mathlib.LinearAlgebra.RootSystem.IsValuedIn

open Set Function
open Submodule (span)
open Module
noncomputable section
namespace RootPairing
variable {ι R S M N : Type*} [CommRing R] [AddCommGroup M] [Module R M] [AddCommGroup N]
  [Module R N] (P : RootPairing ι R M N) (i j : ι)
variable (S : Type*) [CommRing S] [Algebra S R]

theorem lhs_rootSpan_mem_invtSubmodule_reflection (i : ι) :
    P.rootSpan R ∈ Module.End.invtSubmodule (P.reflection i) := by
  rw [Module.End.mem_invtSubmodule, rootSpan]
  intro x hx
  induction hx using Submodule.span_induction with
  | mem y hy =>
    obtain ⟨j, rfl⟩ := hy
    rw [Submodule.mem_comap, LinearEquiv.coe_coe, reflection_apply_root]
    apply Submodule.sub_mem
    · exact Submodule.subset_span <| mem_range_self j
    · exact Submodule.smul_mem _ _ <| Submodule.subset_span <| mem_range_self i
  | zero => simp
  | add y z hy hz hy' hz' => simpa using Submodule.add_mem _ hy' hz'
  | smul y t hy hy' => simpa using Submodule.smul_mem _ _ hy'

end RootPairing
end
