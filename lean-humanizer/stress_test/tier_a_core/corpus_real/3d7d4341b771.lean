import Init.Data.Nat.Fold

set_option linter.missingDocs true -- keep it documented
universe u
namespace Nat

theorem lhs_dfoldRev_succ
    {α : (i : Nat) → (h : i ≤ n + 1 := by omega) → Type u}
    (f : (i : Nat) → (h : i < n + 1) → α (i + 1) → α i) (init : α (n + 1)) :
    dfoldRev (n + 1) f init =
      dfoldRev n (α := fun i h => α i) (fun i h => f i (by omega)) (f n (by omega) init) := by
  simp [dfoldRev]

end Nat
