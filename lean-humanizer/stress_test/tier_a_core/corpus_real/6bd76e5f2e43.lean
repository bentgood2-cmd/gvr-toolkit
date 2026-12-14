import Std.Sat.AIG.RefVec

namespace Std
namespace Sat
namespace AIG
variable {α : Type} [Hashable α] [DecidableEq α] {aig : AIG α}
namespace RefVec

theorem lhs_get_out_bound (s : RefVec aig len) (idx : Nat) (alt : Ref aig) (hidx : len ≤ idx) :
    s.getD idx alt = alt := by
  unfold getD
  split
  · omega
  · rfl

end RefVec
end AIG
end Sat
end Std
