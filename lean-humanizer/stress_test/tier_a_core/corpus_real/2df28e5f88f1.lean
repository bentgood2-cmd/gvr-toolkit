import Std.Data.Iterators.Lemmas.Producers.Range

namespace Std
open Std.PRange Std.Iterators

theorem Ric.lhs_toArray_iter [Least? α] [LE α] [DecidableLE α] [UpwardEnumerable α]
    [LawfulUpwardEnumerableLE α] [Rxc.IsAlwaysFinite α] [LawfulUpwardEnumerable α] {r : Ric α} :
    r.iter.toArray = r.toArray := by
 rfl

end Std
