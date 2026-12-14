import Mathlib.RingTheory.Coalgebra.Equiv

universe u v w
variable {R A B C : Type*}
open Coalgebra
namespace CoalgEquivClass
variable {F R A B : Type*} [CommSemiring R] [AddCommMonoid A] [AddCommMonoid B]
  [Module R A] [Module R B] [CoalgebraStruct R A] [CoalgebraStruct R B]
end CoalgEquivClass
namespace CoalgEquiv
variable [CommSemiring R]
section
variable [AddCommMonoid A] [AddCommMonoid B] [Module R A] [Module R B]
  [CoalgebraStruct R A] [CoalgebraStruct R B]
end
section
variable [AddCommMonoid A] [AddCommMonoid B] [AddCommMonoid C] [Module R A] [Module R B]
  [Module R C] [CoalgebraStruct R A] [CoalgebraStruct R B] [CoalgebraStruct R C]
variable (e e' : A ≃ₗc[R] B)
section
variable {e e'}
end
variable {e₁₂ : A ≃ₗc[R] B} {e₂₃ : B ≃ₗc[R] C}
variable {f : A →ₗc[R] B} (hf : Function.Bijective f)

theorem lhs_toEquiv_ofBijective (f : A →ₗc[R] B) (hf) :
    (ofBijective (f := f) hf).toEquiv = .ofBijective f hf := by ext; rfl

end
end CoalgEquiv
