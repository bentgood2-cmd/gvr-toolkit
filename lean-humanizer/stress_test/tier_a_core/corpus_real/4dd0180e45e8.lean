import Std.Sat.AIG.CachedLemmas

namespace Std
namespace Sat
namespace AIG
variable {α : Type} [Hashable α] [DecidableEq α]

theorem lhs_mkAtomCached_miss_aig (aig : AIG α) (hcache : aig.cache.get? (.atom var) = none) :
    (aig.mkAtomCached var).aig.decls = aig.decls.push (.atom var) := by
  simp only [mkAtomCached]
  split <;> simp_all

end AIG
end Sat
end Std
