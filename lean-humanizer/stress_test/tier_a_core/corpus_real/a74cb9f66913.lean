import Init.Sym.Lemmas

namespace Lean.Sym

theorem UInt64.lhs_eq_eq_false (a b : UInt64) (h : decide (a = b) = false) : (a = b) = False := by simp_all

end Lean.Sym
