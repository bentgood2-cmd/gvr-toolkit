import Mathlib.Topology.Baire.LocallyCompactRegular

open TopologicalSpace Set
variable {X : Type*} [TopologicalSpace X] {s : Set X} [R1Space X] [LocallyCompactSpace X]

theorem IsGδ.lhs_baireSpace_of_t2Space_locallyCompactSpace (hG : IsGδ s) : BaireSpace s := by
  have : LocallyCompactSpace (closure s) := isClosed_closure.locallyCompactSpace
  have : BaireSpace (closure s) := .of_t2Space_locallyCompactSpace
  have : BaireSpace ((↑) ⁻¹' s : Set (closure s)) :=
    (hG.preimage continuous_subtype_val).baireSpace_of_dense
    (by simp [Subtype.dense_iff, inter_eq_right.mpr subset_closure])
  have h_homeo : Homeomorph ((↑) ⁻¹' s : Set (closure s)) s := ⟨⟨fun x => ⟨x, x.2⟩,
    fun x => ⟨⟨x, subset_closure x.2⟩, x.2⟩, by grind, by grind⟩, by fun_prop, by fun_prop⟩
  exact h_homeo.baireSpace

