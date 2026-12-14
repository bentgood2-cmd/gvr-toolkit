import Mathlib.NumberTheory.RamificationInertia.Inertia

namespace Ideal
universe u v
variable {R : Type u} [CommRing R]
variable {S : Type v} [CommRing S] [Algebra R S]
variable (p : Ideal R) (P : Ideal S)
local notation "f" => algebraMap R S
open Module
attribute [local instance] Ideal.Quotient.field
section DecEq
variable {S₁ : Type*} [CommRing S₁] [Algebra R S₁]

theorem lhs_inertiaDeg_p_algebraMap [P.LiesOver p] :
    inertiaDeg' p P = finrank (R ⧸ p) (S ⧸ P) := by
  rw [inertiaDeg', dite_eq_left (over_def P p).symm]

end DecEq
end Ideal
