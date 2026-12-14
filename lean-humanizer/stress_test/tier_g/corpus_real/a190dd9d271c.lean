import Mathlib.MeasureTheory.Constructions.UnitInterval

set_option doc.verso true
set_option doc.verso.suggestions false
open scoped unitInterval
open MeasureTheory Measure Set
namespace unitInterval
open Set
variable (x : I)

theorem lhs_volume_Iic : volume (Iic x) = .ofReal x := by
  simp only [volume_apply, image_subtype_val_Icc_Iic, Real.volume_Icc, sub_zero]

end unitInterval
