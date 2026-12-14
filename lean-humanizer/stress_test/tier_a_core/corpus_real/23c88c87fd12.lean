import Init.Grind.Ring.CommSolver

namespace Lean.Grind.CommRing
open Std
attribute [local instance] Semiring.natCast Ring.intCast
set_option allowUnsafeReducibility true
open AddCommMonoid AddCommGroup NatModule IntModule
open Semiring hiding add_zero add_comm add_assoc
open Ring hiding sub_eq_add_neg
open CommSemiring
section
attribute [local simp] Semiring.pow_zero Semiring.mul_one Semiring.one_mul cond_eq_ite
end
namespace Stepwise
end Stepwise
open Stepwise
open OrderedAdd

theorem lhs_intCast_eq_denoteInt [Field α] (b : Int) : (IntCast.intCast b : α) = denoteInt b := by
  simp [denoteInt_eq]

end Lean.Grind.CommRing
