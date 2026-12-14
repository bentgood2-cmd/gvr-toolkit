import Mathlib.Algebra.EuclideanDomain.Field

set_option doc.verso true
set_option doc.verso.suggestions false
namespace Field
variable {K : Type*} [Field K]

theorem lhs_gcd_eq [DecidableEq K] (a b : K) :
    EuclideanDomain.gcd a b = if a = 0 then b else a := by
  unfold EuclideanDomain.gcd
  split_ifs <;> simp [*, Field.mod_eq]

end Field
