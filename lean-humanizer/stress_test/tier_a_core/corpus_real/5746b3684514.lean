import Std.Sat.AIG.Basic

namespace Std
namespace Sat
variable {α : Type} [Hashable α] [DecidableEq α]
namespace AIG
namespace Fanin
end Fanin

theorem Cache.lhs_get_q_eq_some_iff {decls : Array (Decl α)} {cache : Cache α decls} {decl : Decl α}
    {hit : CacheHit decls decl} :
    cache.get? decl = some hit ↔ cache.val[decl]? = some hit.idx := by
  simp only [Cache.get?]
  split
  next idx hfound =>
    constructor
    · intro h
      cases h
      exact hfound
    · intro h
      rw [hfound] at h
      cases hit
      simp_all
  next hfound => simp [hfound]

end AIG
end Sat
end Std
