import Init.Data.Slice.List.Lemmas

open Std Std.PRange Std.Slice
namespace ListSlice
end ListSlice
namespace List
end List
section ListSubslices
namespace ListSlice

theorem lhs_toArray_mkSlice_ric {xs : ListSlice α} {hi : Nat} :
    xs[*...=hi].toArray = xs.toArray.extract 0 (hi + 1) := by
  simp [← toArray_toList]

end ListSlice
end ListSubslices
