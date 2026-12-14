import Mathlib.CategoryTheory.Opposites

universe v₁ v₂ u₁ u₂
open Opposite
variable {C : Type u₁}
section Quiver
variable [Quiver.{v₁} C]
end Quiver
namespace CategoryTheory
section
variable [CategoryStruct.{v₁} C]
end
open CategoryTheory.Functor
variable [Category.{v₁} C]
section
variable (C)
end
namespace Functor
section
variable {D : Type u₂} [Category.{v₂} D]
variable (C D)
variable {C D}
section Compositions
variable {E : Type*} [Category* E]
end Compositions
section
variable (C)
end
end
end Functor
namespace NatTrans
variable {D : Type u₂} [Category.{v₂} D]
section
variable {F G : C ⥤ D}
end
section
variable {F G H : C ⥤ Dᵒᵖ}
end
section
variable {F G H : Cᵒᵖ ⥤ D}
end
end NatTrans
namespace Iso
variable {X Y : C}
section
variable {D : Type*} [Category* D] {F G : C ⥤ Dᵒᵖ} (e : F ≅ G) (X : C)
end
end Iso
namespace NatIso
variable {D : Type u₂} [Category.{v₂} D]
variable {F G : C ⥤ D}

theorem lhs_op_rightUnitor :
    NatIso.op F.rightUnitor =
    F.op.rightUnitor.symm ≪≫
      isoWhiskerLeft F.op (Functor.opId D).symm ≪≫
      (Functor.opComp _ _).symm := by
  cat_disch

end NatIso
end CategoryTheory
