import Mathlib.Algebra.Polynomial.Eval.Defs

noncomputable section
open Finset AddMonoidAlgebra
open Polynomial
namespace Polynomial
universe u v w y
variable {R : Type u} {S : Type v} {T : Type w} {ι : Type y} {a b : R} {m n : ℕ}
section Semiring
variable [Semiring R] {p q r : R[X]}
section
variable [Semiring S]
variable (f : R →+* S) (x : S)
variable [Semiring T]
end
section Eval₂
section
variable [CommSemiring S] (f : R →+* S) (x : S)
end
end Eval₂
section Eval
variable {x : R}
end Eval
section Comp

theorem lhs_mul_X_add_natCast_comp {n : ℕ} :
    (p * (X + (n : R[X]))).comp q = p.comp q * (q + n) := by
  rw [mul_add, add_comp, mul_X_comp, ← Nat.cast_comm, natCast_mul_comp, Nat.cast_comm, mul_add]

end Comp
end Semiring
end Polynomial
end
