import Mathlib.Algebra.Module.LocalizedModule.Basic

open Module
namespace LocalizedModule
universe u v
variable {R : Type u} [CommSemiring R] (S : Submonoid R)
variable (M : Type v) [AddCommMonoid M] [Module R M]
variable (T : Type*) [CommSemiring T] [Algebra R T] [IsLocalization S T]
variable (T' : Type*) [CommSemiring T'] [Algebra R T'] [IsLocalization S T']
section
variable {M S}
attribute [local instance] smulOfIsLocalization
variable {T}
variable (T)
attribute [local instance] algebraOfIsLocalization
section
variable (S M)
end
end
end LocalizedModule
section IsLocalizedModule
universe u v
variable {R : Type*} [CommSemiring R] (S : Submonoid R)
variable {M M' M'' : Type*} [AddCommMonoid M] [AddCommMonoid M'] [AddCommMonoid M'']
variable {A : Type*} [CommSemiring A] [Algebra R A] [Module A M'] [IsLocalization S A]
variable [Module R M] [Module R M'] [Module R M''] [IsScalarTower R A M']
variable (f : M →ₗ[R] M') (g : M →ₗ[R] M'')
namespace LocalizedModule
end LocalizedModule
namespace IsLocalizedModule
variable [IsLocalizedModule S f]
variable {S}

theorem lhs_mk_p_cancel_p (m : M) (s : S) : s • mk' f m s = f m := by
  rw [Submonoid.smul_def, ← mk'_smul, ← Submonoid.smul_def, mk'_cancel]

end IsLocalizedModule
end IsLocalizedModule
