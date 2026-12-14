import Mathlib.CategoryTheory.Shift.ShiftedHom

namespace CategoryTheory
open Category
variable {C : Type*} [Category* C] {D : Type*} [Category* D] {E : Type*} [Category* E]
  {M : Type*} [AddMonoid M] [HasShift C M] [HasShift D M] [HasShift E M]
namespace ShiftedHom
variable {X Y Z T : C}
section Preadditive
variable [Preadditive C]

theorem lhs_mk₀_neg (m₀ : M) (hm₀ : m₀ = 0) (f : X ⟶ Y) :
    mk₀ m₀ hm₀ (-f) = -mk₀ m₀ hm₀ f := by simp [mk₀]

end Preadditive
end ShiftedHom
end CategoryTheory
