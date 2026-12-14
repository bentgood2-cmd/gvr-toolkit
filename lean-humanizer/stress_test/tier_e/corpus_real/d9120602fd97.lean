import Mathlib.Analysis.RCLike.Basic

open Fintype
open scoped BigOperators ComplexConjugate
section
local notation "𝓚" => algebraMap ℝ _
end
variable {K E : Type*} [RCLike K]
namespace RCLike

theorem lhs_re_mul_ofReal (z : K) (r : ℝ) : re (z * ↑r) = re z * r := by
  rw [mul_comm, re_ofReal_mul, mul_comm]

end RCLike
