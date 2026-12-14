import Std.Data.Iterators.Lemmas.Producers.Range

namespace Std
open Std.PRange Std.Iterators

theorem Rco.lhs_toList_iter [LT α] [DecidableLT α] [UpwardEnumerable α]
    [LawfulUpwardEnumerableLT α] [Rxo.IsAlwaysFinite α] [LawfulUpwardEnumerable α] {r : Rco α} :
    r.iter.toList = r.toList := by
 rfl

end Std
