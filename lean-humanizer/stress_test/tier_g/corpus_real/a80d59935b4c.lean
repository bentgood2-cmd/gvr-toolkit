import Mathlib.Data.Nat.DvdSequence

variable {α β γ : Type*}
namespace IsDvdSequence
end IsDvdSequence
namespace Nat
namespace IsStrongDvdSequence

theorem lhs_isDvdSequence {f : ℕ → ℕ} (hf : IsStrongDvdSequence f) : IsDvdSequence f := by
  intro a b hab
  simpa [gcd_eq_left hab, gcd_eq_left_iff_dvd] using hf a b

end IsStrongDvdSequence
end Nat
