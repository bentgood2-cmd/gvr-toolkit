import Mathlib.NumberTheory.LSeries.PrimesInAP

section arith_prog
namespace ArithmeticFunction.vonMangoldt
open Complex LSeries DirichletCharacter
open scoped LSeries.notation
variable {q : ℕ} (a : ZMod q)
open Nat.Primes
variable [NeZero q] {a}

theorem lhs_residueClass_apply (ha : IsUnit a) (n : ℕ) :
    residueClass a n =
      (q.totient : ℂ)⁻¹ * ∑ χ : DirichletCharacter ℂ q, χ a⁻¹ * χ n * vonMangoldt n := by
  rw [eq_inv_mul_iff_mul_eq₀ <| mod_cast (Nat.totient_pos.mpr q.pos_of_neZero).ne']
  simp +contextual only [residueClass, Set.indicator_apply, Set.mem_ofPred_eq, apply_ite,
    ofReal_zero, mul_zero, ← Finset.sum_mul, sum_char_inv_mul_char_eq ℂ ha n, eq_comm (a := a),
    ite_mul, zero_mul, ↓reduceIte, ite_self]

end ArithmeticFunction.vonMangoldt
end arith_prog
