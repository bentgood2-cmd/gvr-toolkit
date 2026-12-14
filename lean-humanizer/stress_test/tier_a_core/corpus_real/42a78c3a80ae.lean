import Std.Sat.AIG.RefVecOperator.Map

namespace Std
namespace Sat
namespace AIG
namespace RefVec
variable {α : Type} [Hashable α] [DecidableEq α] {aig : AIG α}
namespace LawfulMapOperator
end LawfulMapOperator

theorem lhs_map_le_size {aig : AIG α} (target : MapTarget aig len) :
    aig.decls.size ≤ (map aig target).aig.decls.size := by
  unfold map
  apply map.go_le_size

end RefVec
end AIG
end Sat
end Std
