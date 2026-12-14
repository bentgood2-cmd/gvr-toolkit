import Std.Sat.AIG.RefVecOperator.Map

namespace Std
namespace Sat
namespace AIG
namespace RefVec
variable {α : Type} [Hashable α] [DecidableEq α] {aig : AIG α}
namespace LawfulMapOperator
end LawfulMapOperator
namespace map
end map

theorem lhs_denote_map {aig : AIG α} (target : MapTarget aig len) :
    ∀ (idx : Nat) (hidx : idx < len),
      ⟦(map aig target).aig, (map aig target).vec.get idx hidx, assign⟧
        =
      ⟦target.func aig (target.vec.get idx hidx), assign⟧ := by
  intro idx hidx
  unfold map
  apply map.denote_go
  omega

end RefVec
end AIG
end Sat
end Std
