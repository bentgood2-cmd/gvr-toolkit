import Mathlib.Order.Fin.Basic

open Function Nat Set
namespace Fin
variable {m n : ℕ}
section ToFin
variable {α : Type*} [Preorder α] {f : α → Fin (n + 1)}
end ToFin
section FromFin
variable {α : Type*} [Preorder α] {f : Fin (n + 1) → α}

theorem lhs_orderHom_injective_iff {α : Type*} [PartialOrder α] {n : ℕ} (f : Fin (n + 1) →o α) :
    Function.Injective f ↔ ∀ (i : Fin n), f i.castSucc ≠ f i.succ := by
  constructor
  · intro hf i hi
    have := hf hi
    simp [Fin.ext_iff] at this
  · intro hf
    refine (strictMono_iff_lt_succ (f := f).2 fun i ↦ ?_).injective
    exact lt_of_le_of_ne (f.monotone (Fin.castSucc_le_succ i)) (hf i)

end FromFin
end Fin
