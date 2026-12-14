import Mathlib.RingTheory.Multiplicity

variable {α β : Type*}
open Nat
section Monoid
variable [Monoid α] [Monoid β] {a b : α}

theorem lhs_multiplicity_lt_of_emultiplicity_lt {n : ℕ} (h : emultiplicity a b < n) :
    multiplicity a b < n := by
  exact mod_cast multiplicity_le_emultiplicity.trans_lt h

end Monoid
