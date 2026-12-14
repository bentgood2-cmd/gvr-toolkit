import Mathlib.CategoryTheory.Limits.Shapes.ZeroMorphisms

noncomputable section
universe w v v' u u'
open CategoryTheory
open CategoryTheory.Category
namespace CategoryTheory.Limits
variable (C : Type u) [Category.{v} C]
variable (D : Type u') [Category.{v'} D]
variable {C D}
namespace HasZeroMorphisms
end HasZeroMorphisms
open Opposite HasZeroMorphisms
section
variable [HasZeroMorphisms C]
end
section
variable [HasZeroMorphisms D]
end
namespace IsZero
variable [HasZeroMorphisms C]
end IsZero
namespace HasZeroObject
variable [HasZeroObject C]
open ZeroObject
section HasZeroMorphisms
variable [HasZeroMorphisms C]
end HasZeroMorphisms
open ZeroObject
end HasZeroObject
open ZeroObject
section
variable [HasZeroObject C] [HasZeroMorphisms C]
open ZeroObject
end
section IsIso
variable [HasZeroMorphisms C]
variable [HasZeroObject C]
open ZeroObject
end IsIso
section Image
variable [HasZeroMorphisms C]
variable [HasZeroObject C]
open ZeroObject

theorem image.lhs_ι_zero_p [HasEqualizers C] {X Y : C} {f : X ⟶ Y} (h : f = 0) [HasImage f] :
    image.ι f = 0 := by
  rw [image.eq_fac h]
  simp

end Image
end CategoryTheory.Limits
end
