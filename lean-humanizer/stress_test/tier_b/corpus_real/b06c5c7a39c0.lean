import Mathlib.Data.Fin.VecNotation

namespace Matrix
universe u
variable {α : Type u}
section MatrixNotation
variable {n : ℕ}
end MatrixNotation
variable {m n o : ℕ}
section Val

theorem lhs_cons_val_succ_p {i : ℕ} (h : i.succ < m.succ) (x : α) (u : Fin m → α) :
    vecCons x u ⟨i.succ, h⟩ = u ⟨i, Nat.lt_of_succ_lt_succ h⟩ := by
  simp only [vecCons, Fin.cons, Fin.cases_succ']

end Val
end Matrix
