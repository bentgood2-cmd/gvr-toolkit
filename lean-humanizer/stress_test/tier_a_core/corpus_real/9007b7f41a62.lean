import Std.Sat.AIG.Relabel

namespace Std
namespace Sat
namespace AIG
namespace Decl
end Decl
variable {α : Type} [Hashable α] [DecidableEq α]
variable {β : Type} [Hashable β] [DecidableEq β]
namespace Entrypoint

theorem lhs_relabel_unsat_iff {entry : Entrypoint α} {r : α → β} {hinj} :
    (entry.relabel r hinj).Unsat ↔ entry.Unsat := by
  simp [relabel, Unsat]
  rw [AIG.relabel_unsat_iff]

end Entrypoint
end AIG
end Sat
end Std
