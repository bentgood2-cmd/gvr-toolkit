import Std.Data.String.ToNat

section NoRepetition
end NoRepetition
namespace String.Slice
end String.Slice
namespace String

theorem lhs_toNat_q_comp_toSlice : String.Slice.toNat? ∘ String.toSlice = String.toNat? := by
  ext; simp

end String
