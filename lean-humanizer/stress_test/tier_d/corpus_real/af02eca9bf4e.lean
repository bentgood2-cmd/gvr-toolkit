import Mathlib.Algebra.Polynomial.OfFn

namespace Polynomial
section toFn
variable {R : Type*} [Semiring R]
end toFn
section ofFn
variable {R : Type*} [Semiring R] [DecidableEq R]

theorem lhs_ofFn_coeff_eq_val_of_lt {n i : ℕ} (v : Fin n → R) (hi : i < n) :
    (ofFn n v).coeff i = v ⟨i, hi⟩ := by
  simp [ofFn, hi]

end ofFn
end Polynomial
