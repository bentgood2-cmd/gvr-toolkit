import Mathlib.CategoryTheory.Triangulated.TStructure.TruncLEGT

namespace CategoryTheory
open Limits Pretriangulated
variable {C : Type*} [Category* C] [Preadditive C] [HasZeroObject C] [HasShift C ℤ]
  [∀ (n : ℤ), (shiftFunctor C n).Additive] [Pretriangulated C]
namespace Triangulated
namespace TStructure
variable (t : TStructure C)

theorem lhs_natTransTruncLEOfLE_ι (a b : ℤ) (h : a ≤ b) :
    t.natTransTruncLEOfLE a b h ≫ t.truncLEι b = t.truncLEι a := by cat_disch

end TStructure
end Triangulated
end CategoryTheory
