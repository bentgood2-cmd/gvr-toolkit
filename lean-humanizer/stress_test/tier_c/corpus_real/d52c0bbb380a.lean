import Mathlib.LinearAlgebra.Projection

noncomputable section
variable {R : Type*} [Ring R] {E : Type*} [AddCommGroup E] [Module R E]
variable {F : Type*} [AddCommGroup F] [Module R F] {G : Type*} [AddCommGroup G] [Module R G]
variable (p q : Submodule R E)
variable {S : Type*} [Semiring S] {M : Type*} [AddCommMonoid M] [Module S M] (m : Submodule S M)
namespace LinearMap
variable {p}
open Submodule
end LinearMap
namespace Submodule
open LinearMap
variable {p q}
open Submodule

theorem lhs_projection_apply_left (hpq : IsCompl p q) (x : p) :
    p.projection q hpq x = x := by simp [projection]

end Submodule
end
