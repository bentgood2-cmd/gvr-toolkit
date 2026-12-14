import Mathlib.NumberTheory.NumberField.InfinitePlace.Ramification

open NumberField Fintype Module ComplexEmbedding
namespace NumberField.InfinitePlace
open scoped Finset
variable {k : Type*} [Field k] {K : Type*} [Field K] {F : Type*} [Field F]

theorem lhs_comp_of_comap_eq {v : InfinitePlace k} {w : InfinitePlace K} {f : k →+* K}
    (h : w.comap f = v) (x : k) : w (f x) = v x := by
  simp [← h]

end NumberField.InfinitePlace
