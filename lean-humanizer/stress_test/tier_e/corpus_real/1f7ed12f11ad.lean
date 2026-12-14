import Mathlib.SetTheory.Cardinal.ToNat

universe u v
open Function Set
namespace Cardinal
variable {α : Type u} {c d : Cardinal.{u}}

theorem lhs_toNat_strictMonoOn : StrictMonoOn toNat (Iio ℵ₀) := by
  simp only [← range_natCast, StrictMonoOn, forall_mem_range, toNat_natCast, Nat.cast_lt]
  exact fun _ _ ↦ id

end Cardinal
