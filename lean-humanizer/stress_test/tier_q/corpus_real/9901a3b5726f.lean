import Mathlib.Data.Dyadic.Basic

namespace Dyadic
section Lemmas

theorem lhs_intCast_add (a b : ℤ) : (Int.cast (a + b) : Dyadic) = a + b := by
  simp [← Dyadic.toRat_inj]

end Lemmas
end Dyadic
