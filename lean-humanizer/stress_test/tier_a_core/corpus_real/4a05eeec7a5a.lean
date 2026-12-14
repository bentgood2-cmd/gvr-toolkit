import Init.Data.Fin.Lemmas

open Std
namespace Fin
namespace NatCast
end NatCast
namespace IntCast
end IntCast

theorem lhs_pred_mk_succ (i : Nat) (h : i < n + 1) :
    Fin.pred ⟨i + 1, Nat.add_lt_add_right h 1⟩ (ne_of_val_ne (Nat.ne_of_gt (mk_succ_pos i h))) =
      ⟨i, h⟩ := by
  simp only [Fin.ext_iff, val_pred, Nat.add_sub_cancel]

end Fin
