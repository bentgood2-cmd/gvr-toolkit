import Mathlib.CategoryTheory.Limits.EpiMono

namespace CategoryTheory
open Category Limits
variable {C : Type*} [Category* C] {X Y : C} {f : X ⟶ Y}
section Mono
variable {c : PullbackCone f f}

theorem lhs_mono_iff_fst_eq_snd (hc : IsLimit c) : Mono f ↔ c.fst = c.snd := by
  constructor
  · intro hf
    simpa only [← cancel_mono f] using c.condition
  · intro hf
    constructor
    intro Z g g' h
    obtain ⟨φ, rfl, rfl⟩ := PullbackCone.IsLimit.lift' hc g g' h
    rw [hf]

end Mono
end CategoryTheory
