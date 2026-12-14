import Mathlib.LinearAlgebra.Matrix.Notation

namespace Matrix
universe u uₘ uₙ uₒ
variable {α : Type u} {o n m : ℕ} {m' : Type uₘ} {n' : Type uₙ} {o' : Type uₒ}
open Matrix
section toExpr
open Lean Qq
end toExpr
section Parser
open Lean Meta Elab Term Macro TSyntax PrettyPrinter.Delaborator SubExpr
end Parser
variable (a b : ℕ)
section DotProduct
variable [AddCommMonoid α] [Mul α]
end DotProduct
section Diagonal
variable [Zero α]
end Diagonal
section ColRow
variable {ι : Type*}
end ColRow
section Transpose
end Transpose
section Mul
variable [NonUnitalNonAssocSemiring α]
end Mul
section VecMul
variable [NonUnitalNonAssocSemiring α]
end VecMul
section MulVec
variable [NonUnitalNonAssocSemiring α]

theorem lhs_mulVec_cons {α} [NonUnitalCommSemiring α] (A : m' → Fin n.succ → α) (x : α)
    (v : Fin n → α) : (of A) *ᵥ (vecCons x v) = x • vecHead ∘ A + (of (vecTail ∘ A)) *ᵥ v := by
  ext i
  simp [mulVec, mul_comm]

end MulVec
end Matrix
