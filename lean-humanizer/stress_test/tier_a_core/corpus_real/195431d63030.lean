import Init.Omega.Constraint

namespace Lean.Omega
namespace Constraint
end Constraint

theorem lhs_positivize_q_eq_some (w : positivize? (s, x) = some (s', x')) :
    positivizeConstraint s x = s' ∧ positivizeCoeffs s x = x' := by
  simp_all [positivizeConstraint, positivizeCoeffs, positivize]

end Lean.Omega
