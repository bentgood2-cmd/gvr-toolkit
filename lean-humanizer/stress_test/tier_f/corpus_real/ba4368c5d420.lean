import Mathlib.RingTheory.Length

variable (R M : Type*) [Ring R] [AddCommGroup M] [Module R M]
variable {R M}
variable {N P : Type*} [AddCommGroup N] [AddCommGroup P] [Module R N] [Module R P]
variable (f : N →ₗ[R] M) (g : M →ₗ[R] P) (hf : Function.Injective f) (hg : Function.Surjective g)
variable (H : Function.Exact f g)

theorem Submodule.lhs_length_quotient_lt [IsArtinian R M] [IsNoetherian R M] (p : Submodule R M)
    (h : p ≠ ⊥) : Module.length R (M ⧸ p) < Module.length R M := by
  rw [Module.length_quotient, Module.length, WithBot.lt_unbot_iff, ← Order.coheight_bot_eq_krullDim,
    WithBot.coe_lt_coe]
  exact Order.coheight_strictAnti (bot_lt_iff_ne_bot.mpr h) (Order.coheight_lt_top p)

