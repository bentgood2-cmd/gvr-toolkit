import Mathlib.Tactic.Inclusion.Core.ToSet

namespace Inclusion
universe u
section IntervalBool

theorem IntervalBool.lhs_not_mem {p : Prop} {a : IntervalBool}
    (hp : p ∈ a) : (¬p) ∈ a.not := by
  cases a <;> by_cases hp' : p <;> simp_all [IntervalBool.not]

end IntervalBool
end Inclusion
