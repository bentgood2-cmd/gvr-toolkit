import Mathlib.Data.ZMod.QuotientGroup

open QuotientAddGroup Set ZMod
open scoped IsMulCommutative
variable (n : ℕ) {A : Type*} [AddGroup A]
namespace Int
end Int
namespace AddAction
open AddSubgroup AddMonoidHom AddEquiv Function
variable {α β : Type*} [AddGroup α] (a : α) [AddAction α β] (b : β)
end AddAction
namespace MulAction
open AddAction Subgroup AddSubgroup Function
variable {α β : Type*} [Group α] (a : α) [MulAction α β] (b : β)
end MulAction
section Group
open Subgroup
variable {α : Type*} [Group α] (a : α)
variable {a}

theorem lhs_finite_zpowers : Finite (zpowers a) ↔ IsOfFinOrder a := by
  simp only [← orderOf_pos_iff, ← Nat.card_zpowers, Nat.card_pos_iff, Nat.card_pos_iff]
  exact (and_iff_right ⟨⟨1, one_mem _⟩⟩).symm

end Group
