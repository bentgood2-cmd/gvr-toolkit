import Mathlib.GroupTheory.Subgroup.Centralizer

variable {G G' : Type*} [Group G] [Group G']
namespace Subgroup
variable {H K : Subgroup G}
variable (H)

theorem lhs_center_eq_infi_p {s : Set G} (hs : closure s = ⊤) :
    center G = ⨅ g : s, centralizer {(g : G)} := by
  rw [center_eq_iInf hs, ← iInf_subtype'']

end Subgroup
