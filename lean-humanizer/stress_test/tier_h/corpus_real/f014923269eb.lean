import Mathlib.CategoryTheory.Generator.Basic

universe w' w v₁ v₂ u₁ u₂
open CategoryTheory.Limits Opposite
namespace CategoryTheory
variable {C : Type u₁} [Category.{v₁} C] {D : Type u₂} [Category.{v₂} D]
namespace ObjectProperty
variable (P : ObjectProperty C)
section Equivalence
variable {P}
end Equivalence
section Dual
end Dual
variable {P}
section Adjunction
end Adjunction
section
attribute [local instance] balanced_opposite
end
section Mono
end Mono
section Empty
end Empty
variable (P)
section
variable (X : C)
variable [HasCoproduct (P.coproductFromFamily X)]
end
section
variable (X : C)
variable [HasProduct (P.productToFamily X)]
end
end ObjectProperty
section WellPowered
namespace Subobject
end Subobject
end WellPowered
namespace StructuredArrow
variable (S : D) (T : C ⥤ D)
end StructuredArrow
namespace CostructuredArrow
variable (S : C ⥤ D) (T : D)
end CostructuredArrow
section Equivalence
end Equivalence
section Adjunction
end Adjunction
section Dual
open ObjectProperty
end Dual
open ConcreteCategory
section ZeroMorphisms
variable [HasZeroMorphisms C]

theorem lhs_isCoseparator_iff_of_isLimit_fan {β : Type w} {f : β → C}
    {c : Fan f} (hc : IsLimit c) :
    IsCoseparator c.pt ↔ ObjectProperty.IsCoseparating (.ofObj f) := by
  refine ⟨fun h X Y u v huv => ?_, fun h => isCoseparator_of_isLimit_fan h hc⟩
  refine h.def _ _ fun g => hc.hom_ext fun b => ?_
  simpa using! huv (f b.as) (by simp) (g ≫ c.proj _)

end ZeroMorphisms
end CategoryTheory
