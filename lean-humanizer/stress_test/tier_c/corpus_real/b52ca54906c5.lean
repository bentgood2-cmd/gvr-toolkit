import Mathlib.CategoryTheory.MorphismProperty.Basic

universe w v v' u u'
open CategoryTheory Opposite
noncomputable section
namespace CategoryTheory
namespace MorphismProperty
section
variable (C : Type u) [CategoryStruct.{v} C]
variable {C}
end
section
variable {C : Type u} [Category.{v} C] {D : Type*} [Category* D] {E : Type*} [Category* E]
section
variable (P : MorphismProperty C)
end
end
section
variable {C : Type u} [CategoryStruct.{v} C]
end
section
variable (C : Type u) [Category.{v} C]
section
variable {C}

theorem lhs_isoClosure_eq_self (P : MorphismProperty C) [P.RespectsIso] :
    P.isoClosure = P := by rwa [isoClosure_eq_iff]

end
end
end MorphismProperty
end CategoryTheory
end
