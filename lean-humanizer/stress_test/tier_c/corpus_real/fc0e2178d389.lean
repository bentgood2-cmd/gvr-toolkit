import Mathlib.RingTheory.Multiplicity

variable {α β : Type*}
open Nat
section Monoid
variable [Monoid α] [Monoid β] {a b : α}

theorem FiniteMultiplicity.lhs_multiplicity_le_multiplicity_iff {c d : β} (hab : FiniteMultiplicity a b)
    (hcd : FiniteMultiplicity c d) :
    multiplicity a b ≤ multiplicity c d ↔ ∀ n : ℕ, a ^ n ∣ b → c ^ n ∣ d := by
  rw [← ENat.natCast_le_natCast, ← hab.emultiplicity_eq_multiplicity,
    ← hcd.emultiplicity_eq_multiplicity, emultiplicity_le_emultiplicity_iff]

end Monoid
