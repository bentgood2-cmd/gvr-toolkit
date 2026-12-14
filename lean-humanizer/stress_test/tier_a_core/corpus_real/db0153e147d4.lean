import Std.Sat.AIG.Lemmas

namespace Std
namespace Sat
namespace AIG
variable {α : Type} [Hashable α] [DecidableEq α]

theorem Ref.lhs_denote_not {aig : AIG α} {ref : Ref aig} :
    ⟦aig, ref.not, assign⟧ = !⟦aig, ref, assign⟧ := by
  simp [Ref.not]

end AIG
end Sat
end Std
