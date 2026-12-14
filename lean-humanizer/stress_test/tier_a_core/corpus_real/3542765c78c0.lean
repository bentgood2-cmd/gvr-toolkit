import Std.Data.String.ToInt

namespace String
namespace Slice
end Slice

theorem Slice.lhs_toInt_q_comp_copy : String.toInt? ∘ String.Slice.copy = String.Slice.toInt? := by
  ext; simp

end String
