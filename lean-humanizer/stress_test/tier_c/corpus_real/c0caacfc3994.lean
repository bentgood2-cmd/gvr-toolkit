import Mathlib.RingTheory.RootsOfUnity.Complex

namespace Complex
open Polynomial Real
open scoped Nat Real

theorem lhs_isPrimitiveRoot_neg_I : IsPrimitiveRoot (-I) 4 := by
  simpa only [inv_I] using isPrimitiveRoot_I.inv

end Complex
