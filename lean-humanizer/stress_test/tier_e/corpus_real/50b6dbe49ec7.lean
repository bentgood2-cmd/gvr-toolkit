import Mathlib.MeasureTheory.MeasurableSpace.Card

set_option doc.verso true
set_option doc.verso.suggestions false
universe u v
variable {α : Type u}
open Cardinal Ordinal Set
namespace MeasurableSpace

theorem lhs_generateMeasurableRec_subset (s : Set (Set α)) (i : Ordinal) :
    generateMeasurableRec s i ⊆ { t | GenerateMeasurable s t } := by
  apply WellFoundedLT.induction i
  exact fun i IH t ht => generateMeasurableRec_induction .basic .empty
    (fun u _ ⟨j, hj, hj'⟩ => .compl _ (IH j hj hj')) (fun f H => .iUnion _ fun n => (H n).1) ht

end MeasurableSpace
