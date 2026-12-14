import Mathlib.Topology.Algebra.Affine

set_option doc.verso true
set_option doc.verso.suggestions false
open Topology
namespace AffineMap
variable
  {R V P W Q : Type*}
  [AddCommGroup V] [TopologicalSpace V]
  [AddTorsor V P] [TopologicalSpace P] [IsTopologicalAddTorsor P]
  [AddCommGroup W] [TopologicalSpace W]
  [AddTorsor W Q] [TopologicalSpace Q] [IsTopologicalAddTorsor Q]
section Ring
variable [Ring R] [Module R V] [Module R W]
variable [TopologicalSpace R] [ContinuousSMul R V]
open Filter
section Tendsto
variable {α : Type*} {l : Filter α}
end Tendsto
variable {X : Type*} [TopologicalSpace X] {f₁ f₂ : X → P} {g : X → R} {s : Set X} {x : X}

theorem _root_.ContinuousOn.lhs_lineMap (h₁ : ContinuousOn f₁ s) (h₂ : ContinuousOn f₂ s)
    (hg : ContinuousOn g s) :
    ContinuousOn (fun x ↦ lineMap (f₁ x) (f₂ x) (g x)) s := by
  fun_prop

end Ring
end AffineMap
