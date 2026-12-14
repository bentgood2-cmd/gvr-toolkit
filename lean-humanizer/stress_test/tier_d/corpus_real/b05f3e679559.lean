import Mathlib.RingTheory.Algebraic.Basic

universe u v w
open Module Polynomial nonZeroDivisors
section
variable (R : Type u) {A : Type v} [CommRing R] [Ring A] [Algebra R A]
variable {R}
variable (R A)
variable {R A}
end
section zero_ne_one
variable {R : Type u} {S : Type*} {A : Type v} [CommRing R]
variable [CommRing S] [Ring A] [Algebra R A] [Algebra R S] [Algebra S A]
variable [IsScalarTower R S A]
open IsScalarTower
section
variable {B : Type*} [Ring B] [Algebra R B]
section RingHom
variable [Algebra S B] {FRS FAB : Type*}
section
variable [FunLike FRS R S] [RingHomClass FRS R S] [FunLike FAB A B] [RingHomClass FAB A B]
  (f : FRS) (g : FAB) {a : A}
end
section
variable [EquivLike FRS R S] [RingEquivClass FRS R S] [FunLike FAB A B] [RingHomClass FAB A B]
  (f : FRS) (g : FAB)
end
section
variable [EquivLike FRS R S] [RingEquivClass FRS R S] [EquivLike FAB A B] [RingEquivClass FAB A B]
  (f : FRS) (g : FAB)
end
end RingHom
end
namespace Subalgebra

theorem lhs_algebra_isAlgebraic_bot_left_iff (h : Function.Injective (algebraMap R S)) :
    Algebra.IsAlgebraic (⊥ : Subalgebra R S) S ↔ Algebra.IsAlgebraic R S := by
  simp_rw [Algebra.isAlgebraic_def, isAlgebraic_bot_iff h]

end Subalgebra
end zero_ne_one
