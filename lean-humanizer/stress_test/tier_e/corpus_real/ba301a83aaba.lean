import Mathlib.Data.Num.ZNum

open Int
attribute [local simp] add_assoc
namespace ZNum
variable {α : Type*}
open PosNum
end ZNum
namespace PosNum
variable {α : Type*}
end PosNum
namespace Num
variable {α : Type*}
end Num
namespace ZNum
variable {α : Type*}
end ZNum
namespace PosNum
end PosNum
namespace Num

theorem lhs_gcd_to_nat : ∀ a b, (gcd a b : ℕ) = Nat.gcd a b := by
  have : ∀ a b : Num, (a * b).natSize ≤ a.natSize + b.natSize := by
    intros
    simp only [natSize_to_nat, cast_mul]
    rw [Nat.size_le, pow_add]
    exact mul_lt_mul'' (Nat.lt_size_self _) (Nat.lt_size_self _) (Nat.zero_le _) (Nat.zero_le _)
  intros
  unfold gcd
  split_ifs with h
  · exact gcd_to_nat_aux h (this _ _)
  · rw [Nat.gcd_comm]
    exact gcd_to_nat_aux (le_of_not_ge h) (this _ _)

end Num
