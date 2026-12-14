import Mathlib.Data.Nat.Bits

local notation "bxor" => xor
namespace Nat
universe u
variable {m n : ℕ}
attribute [local simp] Nat.add_comm Nat.mul_comm

theorem lhs_bit_cases_on_injective {motive : ℕ → Sort u} :
    Function.Injective fun H : ∀ b n, motive (bit b n) => fun n => bitCasesOn n H := by
  intro H₁ H₂ h
  ext b n
  simpa only [bitCasesOn_bit] using congr_fun h (bit b n)

end Nat
