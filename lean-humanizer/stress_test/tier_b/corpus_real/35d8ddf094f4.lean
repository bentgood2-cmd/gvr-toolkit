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

theorem upperCentralSeries.lhs_card_image_eq_of_le_nilpotencyClass {a : ℕ}
    (h2 : a ≤ nilpotencyClass G) :
    (upperCentralSeries G '' (Set.Iic a)).ncard = a + 1 := by
  refine Set.ncard_eq_of_bijective (fun _ => upperCentralSeries G ·) ?_ ?_ ?_
  · grind
  · grind
  · intros i j hi hj
    refine (upperCentralSeries.StrictMonoOn G).injOn ?_ ?_ <;> grind

end Subgroup
end WithGroup
