import Mathlib.Topology.UniformSpace.AbstractCompletion

set_option doc.verso true
set_option doc.verso.suggestions false
noncomputable section
open Filter Set Function
attribute [local instance]
  AbstractCompletion.uniformStruct AbstractCompletion.complete AbstractCompletion.separation
namespace AbstractCompletion
universe uα vα vα' uβ vβ uγ vγ
variable {α : Type uα} [UniformSpace α] (pkg : AbstractCompletion.{vα} α)
local notation "hatα" => pkg.space
local notation "ι" => pkg.coe
variable {β : Type uβ}
variable [UniformSpace β]
section Extend
variable {f : α → β}

theorem lhs_inseparable_extend_coe (hf : UniformContinuous f) (x : α) :
    Inseparable (pkg.extend f (ι x)) (f x) := by
  rw [extend_def _ hf]
  exact pkg.isDenseInducing.inseparable_extend hf.continuous.continuousAt

end Extend
end AbstractCompletion
end
