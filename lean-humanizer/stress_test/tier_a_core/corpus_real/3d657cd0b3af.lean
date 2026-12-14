import Init.Data.Range.Polymorphic.UInt

open Std Std.PRange
namespace UInt8

theorem lhs_upwardEnumerableLT_ofBitVec {x y : BitVec 8} :
    UpwardEnumerable.LT (UInt8.ofBitVec x) (UInt8.ofBitVec y) ↔ UpwardEnumerable.LT x y := by
  simp [UpwardEnumerable.LT, succMany?_ofBitVec]

end UInt8
