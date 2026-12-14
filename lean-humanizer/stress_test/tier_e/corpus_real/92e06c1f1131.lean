import Mathlib.Tactic.NormNum.LegendreSymbol

section Lemmas
namespace Mathlib.Meta.NormNum

theorem jacobiSymNat.lhs_double_even (a b c : ℕ) (r : ℤ) (ha : a % 4 = 0) (hb : b % 2 = 1)
    (hc : a / 4 = c) (hr : jacobiSymNat c b = r) : jacobiSymNat a b = r := by
  simp only [jacobiSymNat, ← hr, ← hc, Int.natCast_ediv, Nat.cast_ofNat]
  exact (jacobiSym.div_four_left (mod_cast ha) hb).symm

end Mathlib.Meta.NormNum
end Lemmas
