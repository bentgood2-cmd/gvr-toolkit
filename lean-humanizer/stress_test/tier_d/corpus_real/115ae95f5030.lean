import Mathlib.MeasureTheory.MeasurableSpace.Defs

open Set Function
variable {α β γ δ : Type*} {ι : Sort*} {s t u : Set α}
open scoped MeasureTheory
section
open scoped symmDiff
variable {m : MeasurableSpace α}

theorem MeasurableSet.lhs_imp {p q : α → Prop}
    (hs : MeasurableSet {x | p x}) (ht : MeasurableSet {x | q x}) :
    MeasurableSet {x | p x → q x} := by
  have h_eq : {x | p x → q x} = {x | p x}ᶜ ∪ {x | q x} := by grind
  rw [h_eq]
  exact hs.compl.union ht

end
