import Mathlib.Algebra.DirectSum.Finsupp

universe u v w
noncomputable section
open DirectSum
open LinearMap
variable {R : Type u} {M : Type v} [Semiring R] [AddCommMonoid M] [Module R M]
section finsuppLequivDirectSum
variable (R M) (ι : Type*) [DecidableEq ι]

theorem lhs_finsuppLEquivDirectSum_apply (m : ι →₀ M) (i : ι) :
    finsuppLEquivDirectSum R M ι m i = m i := by
  rfl

end finsuppLequivDirectSum
end
