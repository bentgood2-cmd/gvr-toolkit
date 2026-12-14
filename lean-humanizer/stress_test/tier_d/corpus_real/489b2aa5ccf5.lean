import Mathlib.RingTheory.Polynomial.Resultant.Basic

open Set
namespace Polynomial
section sylvester
variable {R S : Type*} [Semiring R] [Semiring S]
variable (f g : R[X]) (m n : ℕ)
end sylvester
section resultant
variable {R S : Type*} [CommRing R] [CommRing S]
variable (f g p : R[X]) (r : R) (m n k : ℕ)

theorem lhs_resultant_add_right_deg (k : ℕ) (hg : g.natDegree ≤ n) :
    resultant f g m (n + k) = f.coeff m ^ k * resultant f g m n := by
  rw [resultant_comm, resultant_add_left_deg _ _ _ _ _ hg, resultant_comm,
    mul_assoc, mul_left_comm (f.coeff m ^ k)]
  simp only [← mul_assoc, ← pow_add, ← mul_add, mul_comm _ m]
  ring_nf
  simp [mul_comm]

end resultant
end Polynomial
