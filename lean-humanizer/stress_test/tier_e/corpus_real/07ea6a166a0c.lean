import Mathlib.Tactic.Inclusion.Extension.IntervalDyadicReal.Dyadic

set_option doc.verso true
set_option doc.verso.suggestions false
namespace Inclusion.IntervalDyadicReal
open Dyadic
namespace Dyadic
section Shift
variable (d x y : Dyadic) (a b : ℤ) (m n : ℕ)
section toRat
end toRat

theorem lhs_shiftRight_eq_zero : d >>> a = 0 ↔ d = 0 := by
  simpa using shiftRight_inj d 0 a

end Shift
end Dyadic
end Inclusion.IntervalDyadicReal
