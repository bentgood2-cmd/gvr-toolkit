import Mathlib.Logic.Function.DependsOn

set_option doc.verso true
set_option doc.verso.suggestions false
open Function Set
variable {ι : Type*} {α : ι → Type*} {β : Type*}

theorem lhs_dependsOn_iff_factorsThrough {f : (Π i, α i) → β} {s : Set ι} :
    DependsOn f s ↔ FactorsThrough f s.domRestrict := by
  rw [DependsOn, FactorsThrough]
  simp [funext_iff]

