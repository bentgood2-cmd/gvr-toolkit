import Mathlib.Dynamics.PeriodicPts.Defs

open Set
namespace Function
open Function (Commute)
variable {α : Type*} {β : Type*} {f fa : α → α} {fb : β → β} {x y : α} {m n : ℕ}
namespace IsPeriodicPt
end IsPeriodicPt
variable (f)
variable {f}
noncomputable section
open Nat
end -- noncomputable
end Function
namespace Function
section Prod
variable {α β : Type*} {f : α → α} {g : β → β} {x : α × β} {a : α} {b : β} {n : ℕ}
end Prod
section Pi
variable {ι : Type*} {α : ι → Type*} {f : ∀ i, α i → α i} {x : ∀ i, α i} {n : ℕ}
end Pi
end Function
namespace MulAction
open Function
universe u v
variable {α : Type v}
variable {G : Type u} [Group G] [MulAction G α]
variable {M : Type u} [Monoid M] [MulAction M α]

theorem lhs_pow_smul_eq_iff_period_dvd {n : ℕ} {m : M} {a : α} :
    m ^ n • a = a ↔ period m a ∣ n := by
  rw [period_eq_minimalPeriod, ← isPeriodicPt_iff_minimalPeriod_dvd, isPeriodicPt_smul_iff]

end MulAction
