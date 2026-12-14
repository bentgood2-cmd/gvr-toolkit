import Mathlib.LinearAlgebra.LinearPMap

variable {R S T : Type*} [Ring R] [Ring S] [Ring T] {σ : R →+* S} {τ : S →+* T} {E : Type*}
  [AddCommGroup E] [Module R E] {F : Type*} [AddCommGroup F] [Module S F] {G : Type*}
  [AddCommGroup G] [Module T G]
namespace LinearPMap
open Submodule
section kernel
variable {f : E →ₛₗ.[σ] F}

theorem lhs_ker_eq_bot_p : f.ker = ⊥ ↔ ∀ x, f x = 0 → x = 0 := by
  simp [ker, ← LinearMap.le_ker_iff_map, LinearMap.ker_eq_bot']

end kernel
end LinearPMap
