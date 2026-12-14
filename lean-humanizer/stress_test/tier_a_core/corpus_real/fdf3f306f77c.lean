import Init.Data.Slice.Array.Lemmas

open Std Std.Iterators Std.PRange Std.Slice
namespace SubarrayIterator
end SubarrayIterator
namespace Subarray
end Subarray
namespace Array

theorem lhs_toArray_mkSlice_roo {xs : Array α} {lo hi : Nat} :
    xs[lo<...hi].toArray = xs.extract (lo + 1) hi := by
  simp [mkSlice_roo_eq_mkSlice_rco]

end Array
