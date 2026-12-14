import Mathlib.Algebra.Group.Subgroup.Finite

variable {G : Type*} [Group G]
namespace Subgroup
end Subgroup
namespace Subgroup
variable (H K : Subgroup G)

theorem lhs_card_map_of_injective {H : Type*} [Group H] {K : Subgroup G} {f : G →* H}
    (hf : Function.Injective f) :
    Nat.card (map f K) = Nat.card K := by
  apply Nat.card_image_of_injective hf

end Subgroup
