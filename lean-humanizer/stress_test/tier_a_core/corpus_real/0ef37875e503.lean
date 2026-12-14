import Init.Data.Ord.Basic

namespace Ordering
section Lemmas

theorem lhs_then_eq_eq : ∀ {o₁ o₂ : Ordering}, o₁.then o₂ = eq ↔ o₁ = eq ∧ o₂ = eq := by decide

end Lemmas
end Ordering
