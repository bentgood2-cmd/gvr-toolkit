import Init.Data.Range.Polymorphic.IntLemmas

set_option linter.unusedSimpArgs false
set_option doc.verso true
namespace Std.PRange.Int
end Std.PRange.Int
namespace Int
open Std Std.PRange Std.PRange.Int

theorem lhs_size_rco {a b : Int} :
    (a...b).size = (b - a).toNat := by
  simp only [Rco.size, Rxo.HasSize.size, Rxc.HasSize.size]
  omega

end Int
