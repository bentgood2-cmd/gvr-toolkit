import Mathlib.Topology.Sets.Compacts

open Set
variable {α β γ : Type*} [TopologicalSpace α] [TopologicalSpace β] [TopologicalSpace γ]
namespace TopologicalSpace
namespace Compacts

theorem lhs_toCloseds_prod [T2Space α] [T2Space β] (K : Compacts α) (L : Compacts β) :
    (K ×ˢ L).toCloseds = K.toCloseds ×ˢ L.toCloseds := by
  rfl

end Compacts
end TopologicalSpace
