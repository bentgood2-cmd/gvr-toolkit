import Mathlib.Topology.Spectral.ConstructibleTopology

variable {X : Type*} [TopologicalSpace X]
open TopologicalSpace Topology
open scoped Topology

theorem lhs_generateFrom_latticeClosure {α : Type*} (s : Set (Set α)) :
    generateFrom (latticeClosure s) = generateFrom s := by
  let : TopologicalSpace α := generateFrom s
  refine le_antisymm (generateFrom_anti subset_latticeClosure) ?_
  refine le_generateFrom fun o hos => ?_
  induction hos using latticeClosure_sup_inf_induction with
  | mem _ has => exact isOpen_generateFrom_of_mem has
  | sup _ _ _ _ ha hb => exact ha.union hb
  | inf _ _ _ _ ha hb => exact ha.inter hb

