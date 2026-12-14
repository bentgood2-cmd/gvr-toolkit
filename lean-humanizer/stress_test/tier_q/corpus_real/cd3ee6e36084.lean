import Mathlib.Analysis.Complex.Liouville

set_option doc.verso true
set_option doc.verso.suggestions false
open Asymptotics Bornology Filter Function Metric Polynomial Set TopologicalSpace
open scoped Topology Filter NNReal Real
universe u v
variable {E : Type u} [NormedAddCommGroup E] [NormedSpace ℂ E] {F : Type v} [NormedAddCommGroup F]
  [NormedSpace ℂ F]
local postfix:100 "̂" => UniformSpace.Completion
namespace Complex

theorem lhs_norm_deriv_le_aux [CompleteSpace F] {c : ℂ} {R C : ℝ} {f : ℂ → F} (hR : 0 < R)
    (hf : DiffContOnCl ℂ f (ball c R)) (hC : ∀ z ∈ sphere c R, ‖f z‖ ≤ C) :
    ‖deriv f c‖ ≤ C / R := by
  simpa using norm_iteratedDeriv_le_of_forall_mem_sphere_norm_le 1 hR hf hC

end Complex
