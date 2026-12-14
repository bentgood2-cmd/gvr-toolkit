import Mathlib.Order.SuccPred.IntervalSucc

open Set Order
variable {α β : Type*} [LinearOrder α]

theorem lhs_iUnion_Ioc_map_succ_eq_Ioi [OrderBot α] [SuccOrder α] [IsSuccArchimedean α] [LinearOrder β]
    {f : α → β} (hf : ∀ a, f ⊥ ≤ f a) (h2f : ¬BddAbove (range f)) :
    (⋃ a : α, Ioc (f a) (f (succ a))) = Ioi (f ⊥) := by
  simpa using biUnion_Ici_Ioc_map_succ (f := f) (a := ⊥) (by simpa) (by simpa)

