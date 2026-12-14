import Std.Data.HashMap.IteratorLemmas

namespace Std.HashMap.Raw
open Std.Iterators
section EntriesIter
variable {α : Type u} {β : Type v} {m : Raw α β}

theorem lhs_toListRev_iter :
    m.iter.toListRev = m.toList.reverse := by
  simp [Iter.toListRev_eq, toList_iter]

end EntriesIter
end Std.HashMap.Raw
