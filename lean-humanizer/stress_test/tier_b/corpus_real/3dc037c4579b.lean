import Mathlib.MeasureTheory.MeasurableSpace.Constructions

open Set Function MeasureTheory
universe uι
variable {α β γ δ δ' : Type*} {ι : Sort uι} {s : Set α}
section ULift
variable [MeasurableSpace α]
end ULift
section TypeTags
variable [MeasurableSpace α]
end TypeTags
section Nat
variable {mα : MeasurableSpace α}
end Nat
section Quotient
variable [MeasurableSpace α] [MeasurableSpace β]
end Quotient
section Subtype
section
variable [MeasurableSpace α]
end
variable {m : MeasurableSpace α} {mβ : MeasurableSpace β}
end Subtype
section Atoms
variable [MeasurableSpace β]
end Atoms
section Prod
variable {m : MeasurableSpace α} {mβ : MeasurableSpace β} {mγ : MeasurableSpace γ}
end Prod
section Pi
variable {X : δ → Type*} [MeasurableSpace α]
variable [∀ a, MeasurableSpace (X a)] [MeasurableSpace γ]
variable (X)
end Pi
section TProd
open List
variable {X : δ → Type*} [∀ i, MeasurableSpace (X i)]
end TProd
section Sum
variable {m : MeasurableSpace α} {mβ : MeasurableSpace β}
end Sum
section prop
variable [MeasurableSpace α] {p q : α → Prop}
end prop
section Set
variable [MeasurableSpace β] {f g : β → Set α}

theorem lhs_measurable_inter : Measurable (fun p : (Set α) × (Set α) ↦ p.1 ∩ p.2) := by fun_prop

end Set
