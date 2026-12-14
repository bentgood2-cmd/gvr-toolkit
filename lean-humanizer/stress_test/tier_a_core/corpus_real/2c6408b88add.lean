import Std.Data.String.ToNat

section NoRepetition
end NoRepetition
namespace String.Slice
end String.Slice
namespace String

theorem lhs_isNat_of_isDigit {s : String} (hne : s ≠ "")
    (hdigit : ∀ c ∈ s.toList, c.isDigit) : s.isNat = true := by
  apply Slice.isNat_of_isDigit <;> simpa

end String
