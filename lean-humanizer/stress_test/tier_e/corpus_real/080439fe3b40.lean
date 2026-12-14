import Mathlib.Order.WellQuasiOrder

variable {α β : Type*} {r : α → α → Prop} {s : β → β → Prop}

theorem RelIso.lhs_wellQuasiOrdered_iff {α β} {r : α → α → Prop} {s : β → β → Prop} (f : r ≃r s) :
    WellQuasiOrdered r ↔ WellQuasiOrdered s := by
  apply (Equiv.arrowCongr (.refl ℕ) f).forall_congr
  congr! with g a b
  simp [f.map_rel_iff]

