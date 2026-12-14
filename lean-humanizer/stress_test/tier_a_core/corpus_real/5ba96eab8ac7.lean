import Std.Data.String.ToNat

section NoRepetition
end NoRepetition
namespace String.Slice
end String.Slice
namespace String

theorem lhs_toNat_q_append_underscore_append_eq_some {s t : String} {n m : Nat}
    (hs : s.toNat? = some n) (ht : t.toNat? = some m) :
    (s ++ "_" ++ t).toNat? =
      some (10 ^ (t.toList.filter (· != '_')).length * n + m) := by
  rw [toNat?_eq_some_ofDigitChars (isNat_append_underscore_append
    (isNat_of_toNat?_eq_some hs) (isNat_of_toNat?_eq_some ht))]
  simp only [toNat?_eq_some_ofDigitChars (isNat_of_toNat?_eq_some hs),
    toNat?_eq_some_ofDigitChars (isNat_of_toNat?_eq_some ht), ↓Char.isValue,
    Option.some.injEq] at hs ht
  simp only [↓Char.isValue, toList_append, String.reduceToList, List.append_assoc, List.cons_append,
    List.nil_append, List.filter_append, bne_self_eq_false, Bool.false_eq_true, not_false_eq_true,
    List.filter_cons_of_neg, Nat.ofDigitChars_append, hs, Option.some.injEq]
  rw [Nat.ofDigitChars_eq_ofDigitChars_zero, ht]

end String
