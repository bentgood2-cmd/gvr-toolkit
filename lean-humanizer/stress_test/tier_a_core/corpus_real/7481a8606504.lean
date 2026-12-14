import Std.Data.String.ToNat

section NoRepetition
end NoRepetition
namespace String.Slice
end String.Slice
namespace String

theorem Slice.lhs_isNat_comp_copy : String.isNat ∘ String.Slice.copy = String.Slice.isNat := by
  ext; simp

end String
