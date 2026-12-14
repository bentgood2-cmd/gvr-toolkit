import Mathlib.Tactic.FieldSimp.Lemmas

open List
namespace Mathlib.Tactic.FieldSimp
section zpow'
variable {α : Type*}
section
variable [GroupWithZero α]
end
end zpow'
namespace NF
variable {M : Type*}

theorem lhs_mul_eq_eval₂ [CommGroupWithZero M] (r₁ r₂ : ℤ) (x : M) {l₁ l₂ l : NF M}
    (h : l₁.eval * l₂.eval = l.eval) :
    ((r₁, x) ::ᵣ l₁).eval * ((r₂, x) ::ᵣ l₂).eval = ((r₁ + r₂, x) ::ᵣ l).eval := by
  simp only [eval_cons, ← h, zpow'_add]
  ac_rfl

end NF
end Mathlib.Tactic.FieldSimp
