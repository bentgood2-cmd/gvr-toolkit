import Std.Sat.AIG.CachedGatesLemmas

namespace Std
namespace Sat
namespace AIG

theorem lhs_imp_as_aig : ∀ (a b : Bool), (!(a && !b)) = (!a || b) := by
  decide

end AIG
end Sat
end Std
