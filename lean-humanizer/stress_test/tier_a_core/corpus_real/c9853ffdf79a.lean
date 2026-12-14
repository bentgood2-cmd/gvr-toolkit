import Init.Data.Array.Sort.Lemmas

namespace Array
attribute [local instance] boolRelToRel

theorem lhs_sublist_mergeSort {le : α → α → Bool}
    (trans : ∀ (a b c : α), le a b → le b c → le a c)
    (total : ∀ (a b : α), le a b || le b a)
    {ys : List α} (_ : ys.Pairwise (le · ·)) (_ : List.Sublist ys xs.toList) :
    List.Sublist ys (mergeSort xs le).toList := by
  simpa [mergeSort_eq_toArray_mergeSort_toList, Array.toList_zipIdx] using
    List.sublist_mergeSort trans total ‹_› ‹_›

end Array
