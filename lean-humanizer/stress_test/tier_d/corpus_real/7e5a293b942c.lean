import Mathlib.Tactic.ComputeAsymptotics.Multiseries.Monomial.Predicates

namespace Tactic.ComputeAsymptotics
namespace UnitMonomial
namespace AllZero
end AllZero
namespace FirstNonzeroIsPos
end FirstNonzeroIsPos
namespace FirstNonzeroIsNeg

theorem lhs_not_nil : ¬ FirstNonzeroIsNeg [] := by simp [FirstNonzeroIsNeg, sign]

end FirstNonzeroIsNeg
end UnitMonomial
end Tactic.ComputeAsymptotics
