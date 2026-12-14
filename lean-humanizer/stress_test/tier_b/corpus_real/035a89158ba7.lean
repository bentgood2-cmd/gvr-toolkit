import Mathlib.Analysis.Real.Pi.Bounds

open scoped Real
namespace Real
section Tactic
open Lean Elab Tactic Qq
end Tactic

theorem lhs_pi_lt_d4 : π < 3.1416 := by
  -- bound[31416*^-4, Iters -> 9, Rounding -> .9, Precision -> 16]
  pi_upper_bound [
    4756/3363, 14965/8099, 21183/10799, 49188/24713, 2-53/22000, 2-71/117869, 2-47/312092,
    2-17/451533, 2-4/424971]

end Real
