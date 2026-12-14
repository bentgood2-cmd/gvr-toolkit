import Std.Sat.AIG.RefVecOperator.Map

namespace Std
namespace Sat
namespace AIG
namespace RefVec
variable {α : Type} [Hashable α] [DecidableEq α] {aig : AIG α}
namespace LawfulMapOperator

theorem lhs_denote_prefix_cast_ref {aig : AIG α} {input1 input2 : Ref aig}
    {f : (aig : AIG α) → Ref aig → Entrypoint α} [LawfulOperator α Ref f] [LawfulMapOperator α f]
    {h} :
    ⟦f (f aig input1).aig (input2.cast h), assign⟧
      =
    ⟦f aig input2, assign⟧ := by
  rw [LawfulMapOperator.chainable]

end LawfulMapOperator
end RefVec
end AIG
end Sat
end Std
