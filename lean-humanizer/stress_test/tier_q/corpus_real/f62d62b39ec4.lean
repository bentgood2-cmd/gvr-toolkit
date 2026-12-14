import Mathlib.Topology.Algebra.ContinuousMonoidHom

section
open Function
variable (F A B C D E : Type*)
variable [Monoid A] [Monoid B] [Monoid C] [Monoid D]
variable [TopologicalSpace A] [TopologicalSpace B] [TopologicalSpace C] [TopologicalSpace D]
namespace ContinuousMonoidHom
variable {A B C D E}
section
variable {F : Type*} [FunLike F A B]
end
variable (A B C D E)
section CommMonoid
variable [CommMonoid E] [TopologicalSpace E] [ContinuousMul E]
variable {A B C D E}

theorem lhs_mul_apply (f g : A →ₜ* E) (a : A) : (f * g) a = f a * g a := by
  rfl

end CommMonoid
end ContinuousMonoidHom
end
