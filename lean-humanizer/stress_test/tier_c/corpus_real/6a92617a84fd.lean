import Mathlib.FieldTheory.PurelyInseparable.Basic

open Module Polynomial IntermediateField Field
noncomputable section
universe u v w
section General
variable (F E : Type*) [CommRing F] [Ring E] [Algebra F E]
variable (K : Type*) [Ring K] [Algebra F K]
variable {E}
variable {F}
variable {K}
variable (F E K)
section
variable (F : Type u) {E : Type v} [Field F] [Ring E] [IsDomain E] [Algebra F E]
variable (q : ℕ) [ExpChar F q] (x : E)
end
end General
variable (F : Type u) (E : Type v) [Field F] [Field E] [Algebra F E]
variable (K : Type w) [Field K] [Algebra F K]
section Field
namespace IntermediateField
variable (M : IntermediateField F K)
end IntermediateField
variable {E}
variable (E)
namespace IsPurelyInseparable
variable [IsPurelyInseparable F E] (R L : Type*) [CommSemiring R] [Algebra R F] [Algebra R E]
end IsPurelyInseparable
end Field
namespace IntermediateField
end IntermediateField
namespace Field
end Field
namespace separableClosure
variable [Algebra E K] [IsScalarTower F E K] {F E}
end separableClosure
section
open TensorProduct
section Subalgebra
variable (R A : Type*) [CommSemiring R] [CommSemiring A] [Algebra R A] (p : ℕ) [ExpChar A p]
variable {R A p}
end Subalgebra
variable {k K R : Type*} [Field k] [Field K] [Algebra k K] [CommRing R] [Algebra k R]

theorem IsPurelyInseparable.lhs_exists_pow_pow_mem_range_tensorProduct_of_expChar
    [IsPurelyInseparable k K] (q : ℕ) [ExpChar k q] (x : R ⊗[k] K) :
    ∃ n, x ^ q ^ n ∈ (algebraMap R (R ⊗[k] K)).range := by
  nontriviality (R ⊗[k] K)
  obtain (hq | hq) := expChar_is_prime_or_one k q
  · induction x with
    | add x y h h' =>
      have : ExpChar (R ⊗[k] K) q := expChar_of_injective_ringHom (algebraMap k _).injective q
      simp_rw [RingHom.mem_range, ← RingHom.mem_rangeS,
        ← Subalgebra.mem_perfectClosure_iff] at h h' ⊢
      exact add_mem h h'
    | tmul x y =>
      obtain ⟨n, a, ha⟩ := IsPurelyInseparable.pow_mem k q y
      use n
      have : (x ^ q ^ n) ⊗ₜ[k] (y ^ q ^ n) =
          (x ^ q ^ n) ⊗ₜ[k] (1 : K) * (1 : R) ⊗ₜ[k] (y ^ q ^ n) := by
        rw [Algebra.TensorProduct.tmul_mul_tmul, mul_one, one_mul]
      rw [Algebra.TensorProduct.tmul_pow, this]
      refine Subring.mul_mem _ ⟨x ^ q ^ n, rfl⟩ ⟨algebraMap k R a, ?_⟩
      rw [← IsScalarTower.algebraMap_apply, Algebra.TensorProduct.algebraMap_apply,
        Algebra.TensorProduct.tmul_one_eq_one_tmul, ha]
  · subst hq
    have : CharZero k := charZero_of_expChar_one' k
    exact ⟨0, (Algebra.TensorProduct.includeLeft_surjective R _ <|
      IsPurelyInseparable.surjective_algebraMap_of_isSeparable k K) _⟩

end
end
