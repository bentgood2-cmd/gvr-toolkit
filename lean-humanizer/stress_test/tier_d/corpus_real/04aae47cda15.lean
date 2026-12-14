import Mathlib.Dynamics.TopologicalEntropy.DynamicalEntourage

namespace Dynamics
open Prod Set UniformSpace
open scoped SetRel Topology Uniformity
variable {X : Type*} {T : X → X} {U V : SetRel X X} {m n : ℕ} {x y : X}

theorem _root_.Function.Semiconj.lhs_preimage_dynEntourage {Y : Type*} {S : X → X} {T : Y → Y} {φ : X → Y}
    (h : Function.Semiconj φ S T) (U : Set (Y × Y)) (n : ℕ) :
    (map φ φ) ⁻¹' (dynEntourage T U n) = dynEntourage S ((map φ φ) ⁻¹' U) n := by
  rw [dynEntourage, preimage_iInter₂]
  refine iInter₂_congr fun k _ ↦ ?_
  rw [← preimage_comp, ← preimage_comp, map_iterate S S k, map_iterate T T k, map_comp_map,
    map_comp_map, (Function.Semiconj.iterate_right h k).comp_eq]

end Dynamics
