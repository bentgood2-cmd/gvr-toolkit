import Mathlib.Order.Fin.InsertNth

namespace Fin
variable {n : ℕ} {α : Type*} [Preorder α]

theorem lhs_strictMono_insertNth
    {f : Fin (n + 1) → α} (hf : StrictMono f) (i : Fin n) (x : α)
    (hx₁ : f i.castSucc < x) (hx₂ : x < f i.succ) :
    StrictMono (Fin.insertNth i.castSucc.succ (α := fun _ ↦ α) x f) := by
  rw [Fin.strictMono_iff_lt_succ] at hf ⊢
  intro j
  obtain hj | rfl | hj := lt_trichotomy j i.castSucc
  · obtain ⟨j, rfl⟩ := j.eq_castSucc_of_ne_last (Fin.ne_last_of_lt hj)
    grind [insertNth_apply_below, castPred_castSucc]
  · rwa [← succAbove_succ_self i.castSucc, insertNth_apply_succAbove, insertNth_apply_same]
  · obtain ⟨j, rfl⟩ := j.eq_succ_of_ne_zero (Fin.ne_zero_of_lt hj)
    grind [insertNth_apply_same, insertNth_apply_above]

end Fin
