import Mathlib.Combinatorics.SimpleGraph.Prod

set_option doc.verso true
set_option doc.verso.suggestions false
variable {α β γ V V₁ V₂ W W₁ W₂ : Type*}
namespace SimpleGraph
variable {G : SimpleGraph α} {H : SimpleGraph β}
variable (G H)
namespace Iso
end Iso
namespace Walk
variable {G}
variable (G) {H}
variable {G}
end Walk
variable {G H}

theorem lhs_neighborFinset_boxProd (x : α × β)
    [Fintype (G.neighborSet x.1)] [Fintype (H.neighborSet x.2)] [Fintype ((G □ H).neighborSet x)] :
    (G □ H).neighborFinset x =
      (G.neighborFinset x.1 ×ˢ {x.2}).disjUnion ({x.1} ×ˢ H.neighborFinset x.2)
        (Finset.disjoint_product.mpr <| Or.inl <| neighborFinset_disjoint_singleton _ _) := by
  -- swap out the fintype instance for the canonical one
  let : Fintype ((G □ H).neighborSet x) := SimpleGraph.boxProdFintypeNeighborSet _
  convert_to (G □ H).neighborFinset x = _ using 2
  exact Eq.trans (Finset.map_map _ _ _) Finset.attach_map_val

end SimpleGraph
