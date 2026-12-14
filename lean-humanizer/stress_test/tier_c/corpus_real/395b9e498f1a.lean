import Mathlib.AlgebraicTopology.DoldKan.SplitSimplicialObject

namespace CategoryTheory.SimplicialObject
open AlgebraicTopology Limits Category Preadditive Idempotents Opposite DoldKan Simplicial
namespace Splitting
variable {C : Type*} [Category* C] {X : SimplicialObject C}
  (s : Splitting X)
variable [Preadditive C]

theorem lhs_toKaroubiNondegComplexIsoN₁_hom_inv_id_f :
    dsimp% s.toKaroubiNondegComplexIsoN₁.hom.f ≫ s.toKaroubiNondegComplexIsoN₁.inv.f = 𝟙 _ := by
  rw [← dsimp% [-Karoubi.comp_f] Karoubi.comp_f s.toKaroubiNondegComplexIsoN₁.hom
    s.toKaroubiNondegComplexIsoN₁.inv, Iso.hom_inv_id]
  simp

end Splitting
end CategoryTheory.SimplicialObject
