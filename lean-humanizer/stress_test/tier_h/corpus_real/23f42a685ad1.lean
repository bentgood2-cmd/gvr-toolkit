import Mathlib.LinearAlgebra.Matrix.RowCol

variable {l m n o : Type*}
universe u v w
variable {R : Type*} {α : Type v} {β : Type w}
namespace Matrix
variable {ι : Type*}
variable (ι)
variable {M : Matrix m n α} {i : m} {j : n} {b : n → α} {c : m → α}

theorem lhs_map_updateCol [DecidableEq n] (f : α → β) :
    map (updateCol M j c) f = updateCol (M.map f) j (f ∘ c) := by
  ext
  rw [updateCol_apply, map_apply, map_apply, updateCol_apply]
  exact apply_ite f _ _ _

end Matrix
