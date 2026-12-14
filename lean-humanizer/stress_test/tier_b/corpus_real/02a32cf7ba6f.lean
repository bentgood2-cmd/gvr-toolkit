import Mathlib.GroupTheory.Nilpotent

open commutatorElement Subgroup
section WithGroup
variable {G : Type*} [Group G] (N : Subgroup G) [Normal N]
namespace Subgroup
open QuotientGroup
variable (G)
variable {G}
end Subgroup
namespace Group
end Group
open Group
namespace Subgroup
variable (G)
variable {G}
variable (S : Subgroup G)
end Subgroup
section Classical
variable [hG : IsNilpotent G]
namespace Subgroup
end Subgroup
end Classical
namespace Subgroup
end Subgroup
namespace Group
end Group
open QuotientGroup
namespace Subgroup
end Subgroup
namespace Group
end Group
namespace Subgroup
end Subgroup
section Prod
variable {G₁ G₂ : Type*} [Group G₁] [Group G₂]
end Prod
section BoundedPi
variable {η : Type*} {Gs : η → Type*} [∀ i, Group (Gs i)]
end BoundedPi
section FinitePi
variable {η : Type*} {Gs : η → Type*} [∀ i, Group (Gs i)]
end FinitePi
namespace Group
end Group
namespace Subgroup
end Subgroup
namespace IsPGroup
variable {p : ℕ} [hp : Fact p.Prime]
end IsPGroup
end WithGroup
section WithFiniteGroup
open Group Fintype
variable {G : Type*} [hG : Group G]
variable [Finite G]

theorem Group.IsNilpotent.lhs_prime_dvd_card_center [IsNilpotent G] {p : ℕ} [hp : Fact p.Prime]
    (hcard : p ∣ Nat.card G) : p ∣ Nat.card (center G) := by
  obtain P : Sylow p G := Classical.arbitrary ..
  refine dvd_trans ?_ <| (↑P ⊓ center G).card_dvd_of_le inf_le_right
  have hnt := mt (eq_bot_iff_card _).mpr (inf_center_ne_bot_of_normal (P.ne_bot_of_dvd_card hcard))
  exact P.isPGroup.to_inf_left.card_eq_or_dvd.resolve_left hnt

end WithFiniteGroup
