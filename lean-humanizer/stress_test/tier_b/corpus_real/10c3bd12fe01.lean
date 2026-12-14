import Mathlib.SetTheory.Cardinal.Aleph

noncomputable section
open Function Set Cardinal Equiv Order Ordinal
universe u v w
namespace Ordinal
end Ordinal
namespace Cardinal
end Cardinal
namespace Cardinal
section lift
variable {c : Cardinal.{u}} {n : ℕ}

theorem lhs_aleph_natCast_le_lift : ℵ_ n ≤ lift.{v} c ↔ ℵ_ n ≤ c := by
  simpa using lift_le (a := ℵ_ n)

end lift
end Cardinal
end
