import Mathlib.CategoryTheory.Subobject.Lattice

universe w v₁ v₂ u₁ u₂
noncomputable section
open CategoryTheory CategoryTheory.Category CategoryTheory.Limits
variable {C : Type u₁} [Category.{v₁} C] {X Y Z : C}
namespace CategoryTheory
namespace MonoOver
section Top
section
variable [HasPullbacks C]
end
end Top
section Bot
variable [HasInitial C] [InitialMonoClass C]
end Bot
section ZeroOrderBot
variable [HasZeroObject C]
open ZeroObject
end ZeroOrderBot
section Inf
variable [HasPullbacks C]
end Inf
section Sup
variable [HasImages C] [HasBinaryCoproducts C]
end Sup
end MonoOver
namespace Subobject
section OrderTop
section
variable [HasPullbacks C]
end
end OrderTop
section OrderBot
variable [HasInitial C] [InitialMonoClass C]
end OrderBot
section ZeroOrderBot
variable [HasZeroObject C]
open ZeroObject
variable [HasZeroMorphisms C]
end ZeroOrderBot
section Functor
variable (C)
end Functor
section SemilatticeInfTop
variable [HasPullbacks C]

theorem lhs_inf_isPullback {A : C} (f g : Subobject A) :
    IsPullback (ofLE (f ⊓ g) f (by simp)) (ofLE (f ⊓ g) g (by simp)) f.arrow g.arrow := by
  refine ⟨⟨by simp⟩, ⟨PullbackCone.IsLimit.mk _ (fun s ↦ (f ⊓ g).factorThru (s.fst ≫ f.arrow) ?_)
    ?_ (fun s ↦ ?_) fun _ _ h _ ↦ ?_⟩⟩
  · simpa using ⟨factors_comp_arrow s.fst, by simpa [s.condition] using factors_comp_arrow s.snd⟩
  · cat_disch
  · ext
    simp [s.condition]
  · ext
    simp [← h]

end SemilatticeInfTop
end Subobject
end CategoryTheory
end
