import Init.Data.Ord.Basic

namespace Ordering
section Lemmas

theorem lhs_isGE_iff_ne_lt : ∀ {o : Ordering}, o.isGE ↔ ¬o = .lt := by decide

end Lemmas
end Ordering
