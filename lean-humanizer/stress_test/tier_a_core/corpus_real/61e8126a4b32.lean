import Std.Data.String.ToNat

section NoRepetition
end NoRepetition
namespace String.Slice

theorem lhs_toNat_q_congr {s t : String.Slice} (h : s.copy = t.copy) : s.toNat? = t.toNat? := by
  match h' : s.isNat with
  | false => rw [toNat?_eq_none h', toNat?_eq_none (isNat_congr h ▸ h')]
  | true => rw [toNat?_eq_some_ofDigitChars h', toNat?_eq_some_ofDigitChars (isNat_congr h ▸ h'), h]

end String.Slice
