import Mathlib.Data.PFunctor.Univariate.M

set_option doc.verso true
set_option doc.verso.suggestions false
universe u uA uB v w
open Nat Function
open List
variable (F : PFunctor.{uA, uB})
namespace PFunctor
namespace Approx
variable {F}

theorem lhs_approx_eta {n : ℕ} (x : CofixA F (n + 1)) : x = CofixA.intro (head' x) (children' x) := by
  cases x; rfl

end Approx
end PFunctor
