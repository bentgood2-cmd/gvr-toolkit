import Mathlib.Algebra.Homology.DerivedCategory.Ext.ExactSequences

universe w' w v u
namespace CategoryTheory
open Opposite DerivedCategory Pretriangulated Pretriangulated.Opposite
variable {C : Type u} [Category.{v} C] [Abelian C] [HasExt.{w} C]
namespace Abelian
namespace Ext
section CovariantSequence
variable {X : C} {S : ShortComplex C} (hS : S.ShortExact)
variable (X)
section
variable (n₀ n₁ : ℕ) (h : n₀ + 1 = n₁)
open ComposableArrows
end

theorem lhs_postcomp_mk₀_injective_of_mono (L : C) {M N : C} (f : M ⟶ N) [hf : Mono f] :
    Function.Injective ((Ext.mk₀ f).postcomp L (add_zero 0)) := by
  rw [← AddMonoidHom.ker_eq_bot_iff, AddSubgroup.eq_bot_iff_forall]
  intro x hx
  obtain ⟨g, rfl⟩ := Ext.addEquiv₀.symm.surjective x
  simpa [← cancel_mono f] using hx

end CovariantSequence
end Ext
end Abelian
end CategoryTheory
