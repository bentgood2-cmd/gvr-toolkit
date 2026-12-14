import Mathlib.Algebra.Module.LinearMap.Index

noncomputable section
namespace LinearMap
open Function Module
variable {M N : Type*} [AddCommGroup M] [AddCommGroup N]
section Ring
variable {R : Type*} [Ring R] [Module R M] [Module R N] (f : M →ₗ[R] N)
variable {f}
variable [StrongRankCondition R]

theorem lhs_index_of_bijective (hf : Bijective f) :
    f.index = 0 := by
  nontriviality R
  rw [index_of_surjective hf.surjective, ker_eq_bot.mpr hf.injective, finrank_bot, Nat.cast_zero]

end Ring
end LinearMap
end
