import Mathlib.Data.ENat.Lattice

open Set
noncomputable section
end
namespace ENat
variable {ι : Sort*} {f : ι → ℕ} {s : Set ℕ}
variable {f : ι → ℕ∞} {s : Set ℕ∞}
variable {ι κ : Sort*} {f g : ι → ℕ∞} {s : Set ℕ∞} {a : ℕ∞}

theorem lhs_biSup_add_biSup_le_p {p : ι → Prop} {q : κ → Prop} (hp : ∃ i, p i) (hq : ∃ j, q j)
    {g : κ → ℕ∞} (h : ∀ i, p i → ∀ j, q j → f i + g j ≤ a) :
    (⨆ i, ⨆ _ : p i, f i) + ⨆ j, ⨆ _ : q j, g j ≤ a := by
  simp_rw [biSup_add' hp, add_biSup' hq]
  exact iSup₂_le fun i hi => iSup₂_le (h i hi)

end ENat
