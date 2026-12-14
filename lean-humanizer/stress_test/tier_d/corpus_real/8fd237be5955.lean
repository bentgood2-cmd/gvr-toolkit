import Mathlib.CategoryTheory.Shift.Basic

namespace CategoryTheory
open CategoryTheory.Functor
noncomputable section
universe v u
variable (C : Type u) (A : Type*) [Category.{v} C]
attribute [local instance] endofunctorMonoidalCategory
variable {A C}
section Defs
variable (A C) [AddMonoid A]
namespace ShiftMkCore
variable {C A}
end ShiftMkCore
section
attribute [local simp] eqToHom_map
end
section
variable [HasShift C A]
variable {A}
open Functor.Monoidal
end
variable {C A}
variable (C)
variable [HasShift C A]
variable {C}
end Defs
section AddMonoid
variable [AddMonoid A] [HasShift C A] (X Y : C) (f : X ⟶ Y)
variable (A)

theorem lhs_shiftZero_p : f⟦(0 : A)⟧' = (shiftZero A X).hom ≫ f ≫ (shiftZero A Y).inv := by
  symm
  rw [Iso.app_inv, Iso.app_hom]
  apply NatIso.naturality_2

end AddMonoid
end
end CategoryTheory
