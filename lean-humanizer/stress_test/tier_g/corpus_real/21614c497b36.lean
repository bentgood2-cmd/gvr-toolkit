import Mathlib.Analysis.Fourier.BoundedContinuousFunctionChar

open BoundedContinuousFunction Complex
namespace BoundedContinuousFunction
variable {V W : Type*} [AddCommGroup V] [Module ℝ V] [TopologicalSpace V]
    [AddCommGroup W] [Module ℝ W] [TopologicalSpace W]
    {e : AddChar ℝ Circle} {L : V →ₗ[ℝ] W →ₗ[ℝ] ℝ}
    {he : Continuous e} {hL : Continuous fun p : V × W ↦ L p.1 p.2}

theorem lhs_mem_charPoly (f : V →ᵇ ℂ) :
    f ∈ charPoly he hL
      ↔ ∃ w : AddMonoidAlgebra ℂ W, f = fun x ↦ w.coeff.sum (fun a z ↦ z * (e (L x a) : ℂ)) := by
  change f ∈ (charAlgHom he hL).range ↔ _
  simp [BoundedContinuousFunction.ext_iff, funext_iff, eq_comm]

end BoundedContinuousFunction
