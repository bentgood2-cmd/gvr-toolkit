import Std.Data.String.ToInt

namespace String
namespace Slice
end Slice

theorem Slice.lhs_isInt_comp_copy : String.isInt ∘ String.Slice.copy = String.Slice.isInt := by
  ext; simp

end String
