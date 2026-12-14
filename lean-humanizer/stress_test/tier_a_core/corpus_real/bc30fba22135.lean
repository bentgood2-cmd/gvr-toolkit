import Std.Sat.AIG.RelabelNat

namespace Std
namespace Sat
variable {α : Type} [DecidableEq α] [Hashable α]
namespace AIG
namespace RelabelNat
namespace State
end State
namespace State

theorem lhs_ofAIG_find_unique {aig : AIG α} (a : α) (ha : (ofAIG aig)[a]? = some n) :
    ∀ a', (ofAIG aig)[a']? = some n → a = a' := by
  intro a' ha'
  rcases ofAIG.Inv1 aig with ⟨n, hn⟩
  apply Inv1.property <;> assumption

end State
end RelabelNat
end AIG
end Sat
end Std
