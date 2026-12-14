import Mathlib.Algebra.GroupWithZero.Range

namespace MonoidWithZeroHom
open Set Subgroup Submonoid
section mrange
variable {G H : Type*} [MulZeroOneClass G] [MulZeroOneClass H] [Nontrivial H] (f : G →*₀ H)
end mrange
variable {A B : Type*}
section MonoidWithZeroHom
variable [MonoidWithZero A] [MonoidWithZero B] (f : A →*₀ B)
end MonoidWithZeroHom
noncomputable section
variable [MonoidWithZero A] [GroupWithZero B] {f : A →*₀ B}
namespace ValueGroup₀

theorem lhs_restrict₀_of_ne_zero {a : A} (h : f a ≠ 0) :
    restrict₀ f a = (⟨Units.mk0 (f a) h, mem_valueGroup _ ⟨a, rfl⟩⟩ : valueGroup f) := by
  simp [h, restrict₀_apply]

end ValueGroup₀
end
end MonoidWithZeroHom
