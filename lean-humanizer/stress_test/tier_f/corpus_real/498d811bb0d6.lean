import Mathlib.Data.Multiset.ZeroCons

universe v
open List Subtype Nat
variable {α : Type*} {β : Type v} {γ : Type*}
namespace Multiset
section Rec
variable {C : Multiset α → Sort*}
variable {C_0 : C 0} {C_cons : ∀ a m, C m → C (a ::ₘ m)}
  {C_cons_heq :
    ∀ a a' m b, C_cons a (a' ::ₘ m) (C_cons a' m b) ≍ C_cons a' (a ::ₘ m) (C_cons a m b)}
end Rec
section Mem
end Mem
section Subset
variable {s : Multiset α} {a : α}
end Subset
section
variable {s t : Multiset α} {a : α}

theorem lhs_lt_singleton : s < {a} ↔ s = 0 := by
  simp only [lt_iff_le_and_ne, le_singleton, or_and_right, Ne, and_not_self, or_false,
    and_iff_left_iff_imp]
  rintro rfl
  exact (singleton_ne_zero _).symm

end
end Multiset
