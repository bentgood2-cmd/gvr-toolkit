import Init.Data.String.Subslice

set_option doc.verso true
namespace String.Slice
namespace Subslice
end Subslice

theorem lhs_toSlice_subsliceFrom {s : Slice} {newStart : s.Pos} :
    (s.subsliceFrom newStart).toSlice = s.sliceFrom newStart := by
  ext1 <;> simp

end String.Slice
